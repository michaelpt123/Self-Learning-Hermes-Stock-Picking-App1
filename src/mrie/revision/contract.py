"""Frozen policy binding for ``mrie.phase4_revision_comparison.v1``."""

from __future__ import annotations

import hashlib
import importlib.machinery
import json
import os
import re
import stat
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from pydantic_core import PydanticSerializationError

from mrie.errors import MrieError
from mrie.gold.policy import (
    PHASE4_POLICY_V1_SHA256,
    POLICY_ID,
    Phase4Policy,
    load_phase4_policy,
)
from mrie.paths import (
    ensure_governed_directory,
    hold_governed_directory_inventory,
    is_reparse_stat,
    resolve_project_path,
    resolve_project_path_lexically,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.revision.authority import (
    RevisionExecutionPermit,
    validate_revision_execution_permit,
)
from mrie.revision.models import (
    REVISION_COMPARISON_CONTRACT_VERSION,
    ComparisonWindow,
    RevisionComparisonManifest,
    RevisionComparisonResult,
    RevisionValueArtifactReference,
    SnapshotLineage,
    canonical_model_bytes,
    digest_models,
    revision_comparison_artifact_identity,
)
from mrie.revision.scope import (
    REVISION_RAW_EVIDENCE_ROOT,
    REVISION_SILVER_EVIDENCE_ROOT,
)
from mrie.sources.manifests import Identifier, Sha256

if TYPE_CHECKING:
    from mrie.gold.inputs import GoldInputs
    from mrie.revision.values import PublishedRevisionValueBundle, ReconciledRevisionValues


class RevisionContractError(MrieError):
    """Raised when a comparison contract or manifest drifts from its frozen inputs."""


@dataclass(frozen=True, slots=True)
class RevisionComparisonArtifacts:
    """Canonical full result and compact manifest retained as one verified output."""

    contract: Phase4RevisionComparisonContract
    contract_payload: bytes
    contract_relative_path: str
    result: RevisionComparisonResult
    result_payload: bytes
    result_relative_path: str
    manifest: RevisionComparisonManifest
    manifest_payload: bytes
    manifest_relative_path: str

    def __post_init__(self) -> None:
        parsed_contract = parse_contract(self.contract_payload)
        if parsed_contract != self.contract:
            raise RevisionContractError(
                "comparison contract object does not match its canonical retained bytes"
            )
        parsed = parse_comparison_result(self.result_payload)
        if parsed != self.result:
            raise RevisionContractError(
                "comparison result object does not match its canonical detail bytes"
            )
        _validate_result_manifest_binding(self.manifest, parsed, self.result_payload)
        parsed_manifest = parse_manifest(self.manifest_payload)
        if parsed_manifest != self.manifest:
            raise RevisionContractError(
                "comparison manifest object does not match its canonical retained bytes"
            )
        if (
            self.manifest.contract_id != parsed_contract.contract_id
            or self.manifest.contract_sha256
            != hashlib.sha256(self.contract_payload).hexdigest().upper()
            or self.manifest.contract_byte_count != len(self.contract_payload)
        ):
            raise RevisionContractError("comparison manifest does not bind exact contract bytes")
        artifact_id = revision_comparison_artifact_identity(
            self.manifest.contract_id,
            self.manifest.comparison_id,
        )
        expected_result = (
            Path("data/gold/revision-evidence/comparisons")
            / artifact_id
            / f"comparison-result-{hashlib.sha256(self.result_payload).hexdigest().upper()}.json"
        ).as_posix()
        expected_contract = (
            Path("data/gold/revision-evidence/comparisons")
            / artifact_id
            / f"comparison-contract-{hashlib.sha256(self.contract_payload).hexdigest().upper()}.json"
        ).as_posix()
        expected_manifest = (
            Path("data/gold/revision-evidence/comparisons")
            / artifact_id
            / (
                "comparison-manifest-"
                f"{hashlib.sha256(self.manifest_payload).hexdigest().upper()}.json"
            )
        ).as_posix()
        if (
            self.contract_relative_path != expected_contract
            or self.manifest.contract_relative_path != expected_contract
            or self.result_relative_path != expected_result
            or self.manifest.comparison_result_relative_path != expected_result
            or self.manifest_relative_path != expected_manifest
        ):
            raise RevisionContractError("comparison artifact paths are not content-addressed")


FROZEN_ANALYTICAL_POLICY_SHA256: Final[str] = (
    "20AD8072FB572D6282E12DE8E6C2D585DA512F1A6C1A3943CB19FFE845C4CDF9"
)
"""Exact analytical projection of the hash-frozen Phase 4 v1 policy."""

_GIT_EXECUTABLE: Final[str] = r"C:\Program Files\Git\cmd\git.exe" if os.name == "nt" else "git"
_GIT_STAGE_ENTRY: Final[re.Pattern[bytes]] = re.compile(
    rb"(?P<mode>[0-9]{6}) (?P<object>[0-9a-f]+) (?P<stage>[0-3])\t(?P<path>.+)",
)
_IMPORTABLE_EXTENSION_SUFFIXES: Final[tuple[str, ...]] = tuple(
    sorted(
        {suffix.casefold() for suffix in importlib.machinery.EXTENSION_SUFFIXES},
        key=len,
        reverse=True,
    )
)
_BYTECODE_SUFFIXES: Final[tuple[str, ...]] = tuple(
    sorted(
        {
            *(suffix.casefold() for suffix in importlib.machinery.BYTECODE_SUFFIXES),
            ".pyo",
        },
        key=len,
        reverse=True,
    )
)
_REVISION_LAUNCHER_RELATIVE_PATH: Final[PurePosixPath] = PurePosixPath("scripts/revision_run.py")
_SOURCE_ONLY_SCHEMA_VERSION: Final[str] = "mrie.revision_source_only_runtime.v1"


class _FrozenContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


def _canonical_json(document: object) -> str:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def _identity(prefix: str, document: object) -> str:
    digest = hashlib.sha256(_canonical_json(document).encode("utf-8")).hexdigest().upper()
    return f"{prefix}-{digest[:40]}"


def _git_environment() -> dict[str, str]:
    allowed = {"COMSPEC", "PATH", "PATHEXT", "SYSTEMROOT", "TEMP", "TMP", "WINDIR"}
    environment = {key: value for key, value in os.environ.items() if key.upper() in allowed}
    environment.update(
        {
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    return environment


def _runtime_git_output(root: Path, git_dir: Path, *arguments: str) -> bytes:
    try:
        completed = subprocess.run(
            [
                _GIT_EXECUTABLE,
                "--no-pager",
                "--literal-pathspecs",
                f"--git-dir={git_dir}",
                f"--work-tree={root}",
                "-c",
                "core.fsmonitor=false",
                "-c",
                f"core.hooksPath={os.devnull}",
                "-c",
                f"core.excludesFile={os.devnull}",
                "-c",
                f"core.attributesFile={os.devnull}",
                "-c",
                "credential.helper=",
                "-c",
                "diff.external=",
                *arguments,
            ],
            cwd=root,
            check=False,
            capture_output=True,
            env=_git_environment(),
            stdin=subprocess.DEVNULL,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RevisionContractError(
            "Git runtime-source inventory could not be collected safely"
        ) from exc
    if completed.returncode != 0:
        raise RevisionContractError("Git runtime-source inventory could not be collected safely")
    return completed.stdout


def _tracked_runtime_sources(payload: bytes) -> tuple[str, ...]:
    sources: list[str] = []
    for raw_entry in (entry for entry in payload.split(b"\0") if entry):
        match = _GIT_STAGE_ENTRY.fullmatch(raw_entry)
        if match is None:
            raise RevisionContractError("Git runtime-source inventory is invalid")
        try:
            path = match.group("path").decode("utf-8", errors="strict")
        except UnicodeError as exc:
            raise RevisionContractError("Git runtime-source inventory is invalid") from exc
        relative = PurePosixPath(path)
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or "\\" in path
            or relative.parts[:1] != ("src",)
        ):
            raise RevisionContractError("Git runtime-source inventory is invalid")
        if relative.suffix.casefold() != ".py":
            continue
        if relative.parts[:2] != ("src", "mrie"):
            raise RevisionContractError(
                "Adjacent Python source can shadow the verified MRIE runtime"
            )
        if match.group("mode") not in {b"100644", b"100755"} or match.group("stage") != b"0":
            raise RevisionContractError(
                "Git runtime-source inventory requires regular stage-zero Python files"
            )
        sources.append(path)
    ordered = tuple(sorted(sources))
    if (
        not ordered
        or "src/mrie/__init__.py" not in ordered
        or len(ordered) != len(set(ordered))
        or len({item.casefold() for item in ordered}) != len(ordered)
    ):
        raise RevisionContractError("Git runtime-source inventory is invalid")
    return ordered


def _tracked_revision_launcher(payload: bytes) -> str:
    entries = tuple(entry for entry in payload.split(b"\0") if entry)
    if len(entries) != 1:
        raise RevisionContractError("Git revision-launcher inventory is invalid")
    match = _GIT_STAGE_ENTRY.fullmatch(entries[0])
    if match is None:
        raise RevisionContractError("Git revision-launcher inventory is invalid")
    try:
        path = match.group("path").decode("utf-8", errors="strict")
    except UnicodeError as exc:
        raise RevisionContractError("Git revision-launcher inventory is invalid") from exc
    if (
        path != str(_REVISION_LAUNCHER_RELATIVE_PATH)
        or match.group("mode") not in {b"100644", b"100755"}
        or match.group("stage") != b"0"
    ):
        raise RevisionContractError("Git revision-launcher inventory is invalid")
    return path


def _runtime_source_artifact_kind(entry_name: str) -> str | None:
    folded = entry_name.casefold()
    if folded == "__pycache__" or any(folded.endswith(suffix) for suffix in _BYTECODE_SUFFIXES):
        return "bytecode/cache"
    if any(folded.endswith(suffix) for suffix in _IMPORTABLE_EXTENSION_SUFFIXES):
        return "native-extension"
    return None


def _validate_loaded_runtime_modules(
    runtime_root: Path,
    tracked_sources: tuple[str, ...],
    *,
    source_sha256_by_path: dict[str, str] | None = None,
    inventory_sha256: str = "",
    launcher_sha256: str = "",
) -> None:
    """Require the isolated finder and its exact per-module source attestations."""
    if "sitecustomize" in sys.modules or "usercustomize" in sys.modules:
        raise RevisionContractError(
            "Python startup customization is incompatible with source-only runtime identity"
        )
    if (
        sys.flags.isolated != 1
        or sys.flags.no_site != 1
        or sys.flags.dont_write_bytecode != 1
        or not bool(getattr(sys.flags, "safe_path", False))
    ):
        raise RevisionContractError("Revision output requires the isolated source-only launcher")
    if not sys.meta_path:
        raise RevisionContractError("Verified MRIE source-only finder is absent")
    finder = sys.meta_path[0]
    if (
        getattr(finder, "mrie_source_only_schema_version", None) != _SOURCE_ONLY_SCHEMA_VERSION
        or getattr(finder, "mrie_source_only_launcher_sha256", None) != launcher_sha256
        or getattr(finder, "mrie_source_only_inventory_sha256", None) != inventory_sha256
    ):
        raise RevisionContractError("Verified MRIE source-only finder is absent")
    tracked = set(tracked_sources)
    expected_source_sha256 = source_sha256_by_path or {}
    loaded_mrie: set[str] = set()
    for module_name, module in tuple(sys.modules.items()):
        if module_name != "mrie" and not module_name.startswith("mrie."):
            continue
        loaded_mrie.add(module_name)
        module_file = getattr(module, "__file__", None)
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if type(module_file) is not str or type(origin) is not str:
            raise RevisionContractError("Loaded MRIE module lacks an exact source-only origin")
        module_path = Path(os.path.abspath(module_file))
        origin_path = Path(os.path.abspath(origin))
        if (
            os.path.normcase(module_path) != os.path.normcase(origin_path)
            or module_path.suffix.casefold() != ".py"
        ):
            raise RevisionContractError(
                "Loaded MRIE module did not originate from exact Python source"
            )
        try:
            relative = module_path.relative_to(runtime_root).as_posix()
        except ValueError as exc:
            raise RevisionContractError(
                "Loaded MRIE module is outside the governed source inventory"
            ) from exc
        if relative not in tracked:
            raise RevisionContractError(
                "Loaded MRIE module is outside the governed source inventory"
            )
        expected_attestation = (
            _SOURCE_ONLY_SCHEMA_VERSION,
            str(_REVISION_LAUNCHER_RELATIVE_PATH),
            launcher_sha256,
            inventory_sha256,
            relative,
            expected_source_sha256.get(relative),
        )
        loader = getattr(spec, "loader", None)
        if (
            expected_attestation[-1] is None
            or getattr(loader, "mrie_source_only_attestation", None) != expected_attestation
        ):
            raise RevisionContractError("Loaded MRIE module lacks exact source-only attestation")
    if not {"mrie", "mrie.revision.contract"}.issubset(loaded_mrie):
        raise RevisionContractError("Required MRIE source-only modules are absent")


def _revision_implementation_identity_for_root(root: Path) -> str:
    """Bind every tracked MRIE Python source while holding its exact namespace."""
    files: list[dict[str, object]] = []
    try:
        runtime_root = validate_project_root(root)
        git_dir = resolve_project_path(
            runtime_root / ".git",
            runtime_root,
            require_exists=True,
        )
        git_stat = os.lstat(git_dir)
        if is_reparse_stat(git_stat) or not stat.S_ISDIR(git_stat.st_mode):
            raise RevisionContractError("Governed Git directory identity is invalid")
        top_level = (
            _runtime_git_output(
                runtime_root,
                git_dir,
                "rev-parse",
                "--show-toplevel",
            )
            .decode("utf-8", errors="strict")
            .strip()
        )
        absolute_git_dir = (
            _runtime_git_output(
                runtime_root,
                git_dir,
                "rev-parse",
                "--absolute-git-dir",
            )
            .decode("utf-8", errors="strict")
            .strip()
        )
        if os.path.normcase(os.path.abspath(top_level)) != os.path.normcase(
            os.path.abspath(runtime_root)
        ) or os.path.normcase(os.path.abspath(absolute_git_dir)) != os.path.normcase(
            os.path.abspath(git_dir)
        ):
            raise RevisionContractError("Governed Git worktree identity is invalid")

        source_root = resolve_project_path(
            runtime_root / "src",
            runtime_root,
            require_exists=True,
        )
        with hold_governed_directory_inventory(
            source_root,
            runtime_root,
            recursive=True,
            hold_regular_files=True,
        ) as entries:
            actual_sources: list[str] = []
            for entry in entries:
                if is_reparse_stat(entry.stat_result):
                    raise RevisionContractError("MRIE runtime-source tree contains a reparse point")
                artifact_kind = _runtime_source_artifact_kind(entry.name)
                if artifact_kind is not None:
                    raise RevisionContractError(
                        f"MRIE source tree contains a forbidden {artifact_kind} shadow artifact"
                    )
                if entry.path.suffix.casefold() != ".py":
                    continue
                if not stat.S_ISREG(entry.stat_result.st_mode):
                    raise RevisionContractError("MRIE Python runtime source is not a regular file")
                relative_path = entry.path.relative_to(runtime_root).as_posix()
                if not relative_path.startswith("src/mrie/"):
                    raise RevisionContractError(
                        "Adjacent Python source can shadow the verified MRIE runtime"
                    )
                actual_sources.append(relative_path)
            actual = tuple(sorted(actual_sources))
            if (
                not actual
                or len(actual) != len(set(actual))
                or len({item.casefold() for item in actual}) != len(actual)
            ):
                raise RevisionContractError("Guarded MRIE runtime-source inventory is invalid")

            stage_payload = _runtime_git_output(
                runtime_root,
                git_dir,
                "ls-files",
                "--stage",
                "-z",
                "--",
                "src",
            )
            tracked = _tracked_runtime_sources(stage_payload)
            if actual != tracked:
                raise RevisionContractError(
                    "Guarded MRIE runtime-source inventory does not match Git"
                )
            for relative_path_text in tracked:
                payload = safe_read_bytes(
                    runtime_root / Path(relative_path_text),
                    runtime_root,
                )
                files.append(
                    {
                        "path": relative_path_text,
                        "byte_count": len(payload),
                        "sha256": hashlib.sha256(payload).hexdigest().upper(),
                    }
                )
            launcher_stage_payload = _runtime_git_output(
                runtime_root,
                git_dir,
                "ls-files",
                "--stage",
                "-z",
                "--",
                str(_REVISION_LAUNCHER_RELATIVE_PATH),
            )
            launcher_relative_path = _tracked_revision_launcher(launcher_stage_payload)
            launcher_payload = safe_read_bytes(
                runtime_root / Path(launcher_relative_path),
                runtime_root,
            )
            launcher = {
                "path": launcher_relative_path,
                "byte_count": len(launcher_payload),
                "sha256": hashlib.sha256(launcher_payload).hexdigest().upper(),
            }
            if (
                _runtime_git_output(
                    runtime_root,
                    git_dir,
                    "ls-files",
                    "--stage",
                    "-z",
                    "--",
                    "src",
                )
                != stage_payload
            ):
                raise RevisionContractError(
                    "Git runtime-source inventory changed during verification"
                )
            if (
                _runtime_git_output(
                    runtime_root,
                    git_dir,
                    "ls-files",
                    "--stage",
                    "-z",
                    "--",
                    str(_REVISION_LAUNCHER_RELATIVE_PATH),
                )
                != launcher_stage_payload
            ):
                raise RevisionContractError(
                    "Git revision-launcher inventory changed during verification"
                )
            source_inventory_sha256 = (
                hashlib.sha256(_canonical_json(files).encode("utf-8")).hexdigest().upper()
            )
            executing_root = Path(os.path.abspath(__file__)).parents[3]
            if os.path.normcase(os.path.abspath(executing_root)) == os.path.normcase(
                os.path.abspath(runtime_root)
            ):
                _validate_loaded_runtime_modules(
                    runtime_root,
                    tracked,
                    source_sha256_by_path={
                        str(item["path"]): str(item["sha256"]) for item in files
                    },
                    inventory_sha256=source_inventory_sha256,
                    launcher_sha256=str(launcher["sha256"]),
                )
    except RevisionContractError:
        raise
    except (MrieError, OSError, UnicodeError, ValueError) as exc:
        raise RevisionContractError(
            "Runtime implementation identity could not be established safely"
        ) from exc

    document = {
        "schema_version": "mrie.revision_runtime_implementation.v4",
        "python_implementation": sys.implementation.name,
        "python_version": ".".join(str(item) for item in sys.version_info[:3]),
        "python_cache_tag": sys.implementation.cache_tag,
        "python_isolation_flags": {
            "isolated": sys.flags.isolated,
            "no_site": sys.flags.no_site,
            "dont_write_bytecode": sys.flags.dont_write_bytecode,
            "safe_path": int(bool(getattr(sys.flags, "safe_path", False))),
        },
        "source_import_policy": _SOURCE_ONLY_SCHEMA_VERSION,
        "source_inventory_sha256": source_inventory_sha256,
        "launcher": launcher,
        "files": files,
    }
    digest = hashlib.sha256(_canonical_json(document).encode("utf-8")).hexdigest().upper()
    return f"mrie.revision-runtime.v4:{digest}"


def revision_implementation_identity() -> str:
    """Hash the complete tracked MRIE Python surface and current Python runtime."""
    lexical_module_path = Path(os.path.abspath(__file__))
    return _revision_implementation_identity_for_root(lexical_module_path.parents[3])


def require_revision_source_only_runtime(root: Path) -> str:
    """Bind output-producing revision work to the exact isolated launcher root."""
    validated_root = validate_project_root(root)
    executing_root = Path(os.path.abspath(__file__)).parents[3]
    if os.path.normcase(os.path.abspath(validated_root)) != os.path.normcase(
        os.path.abspath(executing_root)
    ):
        raise RevisionContractError(
            "Revision output is limited to the exact source-only runtime root"
        )
    return revision_implementation_identity()


def revision_configuration_fingerprint(root: Path) -> str:
    """Hash the exact contained paths and offline mode used for both sides."""
    validated_root = validate_project_root(root)
    resolved_raw = resolve_project_path_lexically(
        REVISION_RAW_EVIDENCE_ROOT,
        validated_root,
    )
    resolved_silver = resolve_project_path_lexically(
        REVISION_SILVER_EVIDENCE_ROOT,
        validated_root,
    )
    document = {
        "schema_version": "mrie.revision_runtime_configuration.v1",
        "mode": "OFFLINE_RECEIVED_VINTAGE_COMPARISON",
        "raw_path": resolved_raw.relative_to(validated_root).as_posix(),
        "silver_path": resolved_silver.relative_to(validated_root).as_posix(),
    }
    return hashlib.sha256(_canonical_json(document).encode("utf-8")).hexdigest().upper()


def revision_dependency_lock_sha256(root: Path) -> str:
    """Hash the governed project-local dependency lock used by the comparison."""
    validated_root = validate_project_root(root)
    payload = safe_read_bytes(validated_root / "requirements.lock", validated_root)
    return hashlib.sha256(payload).hexdigest().upper()


def analytical_policy_document(policy: Phase4Policy) -> dict[str, object]:
    """Project every analytical parameter while excluding only input lineage/window."""
    inputs = policy.inputs.model_dump(mode="json", warnings="error")
    input_semantics = {
        key: value
        for key, value in inputs.items()
        if key not in {"raw_snapshot_id", "raw_snapshot_manifest_sha256"}
    }
    calendar = policy.calendar.model_dump(mode="json", warnings="error")
    calendar_semantics = {
        key: value
        for key, value in calendar.items()
        if key not in {"first_session", "last_session", "session_count"}
    }
    return {
        "policy_identity": policy.policy.model_dump(mode="json", warnings="error"),
        "input_semantics": input_semantics,
        "calendar_semantics": calendar_semantics,
        "universe": policy.universe.model_dump(mode="json", warnings="error"),
        "measures": policy.measures.model_dump(mode="json", warnings="error"),
        "leadership": policy.leadership.model_dump(mode="json", warnings="error"),
        "handoffs": policy.handoffs.model_dump(mode="json", warnings="error"),
        "report_classification": policy.report_classification.model_dump(
            mode="json", warnings="error"
        ),
        "missing_data": policy.missing_data.model_dump(mode="json", warnings="error"),
        "invalidation": list(policy.invalidation),
    }


class AnalyticalPolicyBinding(_FrozenContractModel):
    """Canonical, hash-bound copy of the baseline analytical parameter projection."""

    canonical_json: str = Field(min_length=2)
    sha256: Sha256

    @model_validator(mode="after")
    def validate_binding(self) -> AnalyticalPolicyBinding:
        try:
            parsed = json.loads(self.canonical_json)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("analytical parameter binding is not valid JSON") from exc
        if not isinstance(parsed, dict) or _canonical_json(parsed) != self.canonical_json:
            raise ValueError("analytical parameter binding is not canonical JSON")
        digest = hashlib.sha256(self.canonical_json.encode("utf-8")).hexdigest().upper()
        if digest != self.sha256:
            raise ValueError("analytical parameter binding hash does not match")
        return self

    @classmethod
    def from_policy(cls, policy: Phase4Policy) -> AnalyticalPolicyBinding:
        canonical = _canonical_json(analytical_policy_document(policy))
        return cls(
            canonical_json=canonical,
            sha256=hashlib.sha256(canonical.encode("utf-8")).hexdigest().upper(),
        )


class Phase4RevisionComparisonContract(_FrozenContractModel):
    """Execution contract that permits lineage variation but no analytical drift."""

    schema_version: Literal["mrie.phase4_revision_comparison.v1"] = (
        "mrie.phase4_revision_comparison.v1"
    )
    contract_id: Identifier
    baseline_policy_id: Literal["mrie.phase4_baseline.v1"] = "mrie.phase4_baseline.v1"
    baseline_policy_sha256: Sha256
    analytical_parameters: AnalyticalPolicyBinding
    prior_snapshot: SnapshotLineage
    later_snapshot: SnapshotLineage
    comparison_window: ComparisonWindow
    implementation_identity: str = Field(min_length=1, max_length=255)
    configuration_fingerprint: str = Field(min_length=1, max_length=255)
    dependency_lock_sha256: Sha256
    claim_ceiling: Literal["INFERRED"] = "INFERRED"

    @model_validator(mode="after")
    def validate_contract(self) -> Phase4RevisionComparisonContract:
        if self.baseline_policy_sha256 != PHASE4_POLICY_V1_SHA256:
            raise ValueError("comparison contract does not bind the frozen baseline bytes")
        if self.analytical_parameters.sha256 != FROZEN_ANALYTICAL_POLICY_SHA256:
            raise ValueError("comparison contract does not bind the frozen analytical policy")
        if (
            self.prior_snapshot.raw_snapshot_id == self.later_snapshot.raw_snapshot_id
            or self.prior_snapshot.raw_snapshot_manifest_sha256
            == self.later_snapshot.raw_snapshot_manifest_sha256
        ):
            raise ValueError("comparison contract requires distinct raw received vintages")
        if (
            self.prior_snapshot.silver_snapshot_id == self.later_snapshot.silver_snapshot_id
            or self.prior_snapshot.silver_snapshot_manifest_sha256
            == self.later_snapshot.silver_snapshot_manifest_sha256
        ):
            raise ValueError("comparison contract requires distinct silver received vintages")
        if self.comparison_window != ComparisonWindow(
            first_session=date(2025, 1, 27),
            last_session=date(2026, 8, 28),
            session_count=400,
        ):
            raise ValueError("comparison contract must use the frozen original 400-session window")
        expected = _identity(
            "revision-contract",
            self.model_dump(mode="json", exclude={"contract_id"}, warnings="error"),
        )
        if self.contract_id != expected:
            raise ValueError("comparison contract identity does not match its bindings")
        return self

    @classmethod
    def create(
        cls,
        *,
        baseline_policy_sha256: str,
        analytical_parameters: AnalyticalPolicyBinding,
        prior_snapshot: SnapshotLineage,
        later_snapshot: SnapshotLineage,
        comparison_window: ComparisonWindow,
        implementation_identity: str,
        configuration_fingerprint: str,
        dependency_lock_sha256: str,
    ) -> Phase4RevisionComparisonContract:
        payload = {
            "schema_version": REVISION_COMPARISON_CONTRACT_VERSION,
            "baseline_policy_id": POLICY_ID,
            "claim_ceiling": "INFERRED",
            "baseline_policy_sha256": baseline_policy_sha256,
            "analytical_parameters": analytical_parameters,
            "prior_snapshot": prior_snapshot,
            "later_snapshot": later_snapshot,
            "comparison_window": comparison_window,
            "implementation_identity": implementation_identity,
            "configuration_fingerprint": configuration_fingerprint,
            "dependency_lock_sha256": dependency_lock_sha256,
        }
        return cls(
            contract_id=_identity("revision-contract", _jsonable(payload)),
            baseline_policy_sha256=baseline_policy_sha256,
            analytical_parameters=analytical_parameters,
            prior_snapshot=prior_snapshot,
            later_snapshot=later_snapshot,
            comparison_window=comparison_window,
            implementation_identity=implementation_identity,
            configuration_fingerprint=configuration_fingerprint,
            dependency_lock_sha256=dependency_lock_sha256,
        )


def _jsonable(value: object) -> object:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", warnings="error")
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def build_revision_comparison_contract(
    policy: Phase4Policy,
    policy_sha256: str,
    *,
    prior_snapshot: SnapshotLineage,
    later_snapshot: SnapshotLineage,
    comparison_window: ComparisonWindow,
    implementation_identity: str,
    configuration_fingerprint: str,
    dependency_lock_sha256: str,
) -> Phase4RevisionComparisonContract:
    """Build a contract only after exact reconciliation to the frozen baseline."""
    if policy_sha256.upper() != PHASE4_POLICY_V1_SHA256:
        raise RevisionContractError("baseline policy SHA-256 is not the frozen v1 identity")
    binding = AnalyticalPolicyBinding.from_policy(policy)
    if binding.sha256 != FROZEN_ANALYTICAL_POLICY_SHA256:
        raise RevisionContractError("comparison analytical parameters drift from the baseline")
    contract = Phase4RevisionComparisonContract.create(
        baseline_policy_sha256=policy_sha256.upper(),
        analytical_parameters=binding,
        prior_snapshot=prior_snapshot,
        later_snapshot=later_snapshot,
        comparison_window=comparison_window,
        implementation_identity=implementation_identity,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=dependency_lock_sha256,
    )
    validate_contract_against_policy(contract, policy, policy_sha256)
    return contract


def build_contract_from_frozen_policy(
    root: Path,
    *,
    prior_snapshot: SnapshotLineage,
    later_snapshot: SnapshotLineage,
    comparison_window: ComparisonWindow,
    implementation_identity: str,
    configuration_fingerprint: str,
    dependency_lock_sha256: str,
) -> Phase4RevisionComparisonContract:
    """Use the existing strict policy loader; never bypass or weaken its hash gate."""
    policy, policy_sha256 = load_phase4_policy(root)
    return build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=prior_snapshot,
        later_snapshot=later_snapshot,
        comparison_window=comparison_window,
        implementation_identity=implementation_identity,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=dependency_lock_sha256,
    )


def _strict_contract_copy(
    contract: Phase4RevisionComparisonContract,
) -> Phase4RevisionComparisonContract:
    try:
        return Phase4RevisionComparisonContract.model_validate(
            contract.model_dump(mode="python", warnings="error"),
            strict=True,
        )
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise RevisionContractError("comparison contract failed strict revalidation") from exc


def validate_contract_against_policy(
    contract: Phase4RevisionComparisonContract,
    policy: Phase4Policy,
    policy_sha256: str,
) -> None:
    """Reject byte, parameter, window, or policy-identity drift."""
    contract = _strict_contract_copy(contract)
    if policy.policy.id != POLICY_ID or policy_sha256.upper() != PHASE4_POLICY_V1_SHA256:
        raise RevisionContractError("comparison policy identity differs from frozen baseline v1")
    expected_binding = AnalyticalPolicyBinding.from_policy(policy)
    if expected_binding.sha256 != FROZEN_ANALYTICAL_POLICY_SHA256:
        raise RevisionContractError("comparison analytical parameters drift from the baseline")
    if contract.analytical_parameters != expected_binding:
        raise RevisionContractError("comparison analytical parameters drift from the baseline")
    expected_window = ComparisonWindow(
        first_session=date.fromisoformat(policy.calendar.first_session),
        last_session=date.fromisoformat(policy.calendar.last_session),
        session_count=policy.calendar.session_count,
    )
    if contract.comparison_window != expected_window:
        raise RevisionContractError("comparison window differs from the frozen baseline")


def canonical_contract_bytes(contract: Phase4RevisionComparisonContract) -> bytes:
    """Return deterministic contract bytes after strict revalidation."""
    try:
        validated = Phase4RevisionComparisonContract.model_validate(
            contract.model_dump(mode="python", warnings="error"), strict=True
        )
        return canonical_model_bytes(validated)
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise RevisionContractError("comparison contract could not be canonicalized") from exc


def parse_contract(payload: bytes) -> Phase4RevisionComparisonContract:
    """Parse a contract only if its bytes are canonical and its identity reconciles."""
    try:
        parsed = Phase4RevisionComparisonContract.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise RevisionContractError("comparison contract content is invalid") from exc
    if canonical_contract_bytes(parsed) != payload:
        raise RevisionContractError("comparison contract content is not canonical")
    return parsed


def _gold_inputs_from_revision_evidence(
    evidence: ReconciledRevisionValues,
    manifest: object,
    manifest_sha256: str,
) -> GoldInputs:
    """Derive baseline inputs only from the already reconciled revision evidence."""
    from mrie.gold.inputs import GoldInputs
    from mrie.silver.manifests import SilverSnapshotManifest
    from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS

    if not isinstance(manifest, SilverSnapshotManifest):
        raise RevisionContractError("revision comparison loaded an invalid silver manifest")
    indexed = {
        (
            value.key.instrument_version_id,
            value.key.session_date,
            value.key.field_name,
        ): value
        for value in evidence.values
    }
    prices: dict[str, tuple[float, ...]] = {}
    volumes: dict[str, tuple[float, ...]] = {}
    try:
        for symbol in CORE_UNIVERSE_SYMBOLS:
            instrument_id = f"{symbol}:{manifest.universe_version_id}"
            prices[symbol] = tuple(
                float(
                    Decimal(
                        indexed[
                            (instrument_id, session_date, "price.adjusted_close")
                        ].canonical_decimal
                    )
                )
                for session_date in evidence.session_dates
            )
            volumes[symbol] = tuple(
                float(
                    Decimal(
                        indexed[(instrument_id, session_date, "volume.shares")].canonical_decimal
                    )
                )
                for session_date in evidence.session_dates
            )
    except KeyError as exc:
        raise RevisionContractError(
            "revision evidence cannot derive complete baseline inputs"
        ) from exc
    return GoldInputs(
        silver_snapshot_id=manifest.snapshot_id,
        silver_manifest=manifest,
        silver_manifest_sha256=manifest_sha256,
        session_dates=evidence.session_dates,
        prices=prices,
        volumes=volumes,
        max_availability_time=max(
            partition.max_availability_time for partition in manifest.partitions
        ),
    )


def _load_verified_revision_side(
    *,
    root: Path,
    lineage: SnapshotLineage,
    permit: RevisionExecutionPermit,
) -> tuple[
    GoldInputs,
    ReconciledRevisionValues,
    datetime,
    PublishedRevisionValueBundle,
]:
    """Publish-or-verify companions and use only their strictly reloaded bytes."""
    from mrie.revision.values import publish_revision_value_bundle

    published = publish_revision_value_bundle(
        root=root,
        lineage=lineage,
        permit=permit,
    )
    evidence = published.evidence
    manifest = published.silver_manifest
    manifest_sha256 = published.silver_manifest_sha256
    inputs = _gold_inputs_from_revision_evidence(evidence, manifest, manifest_sha256)
    return inputs, evidence, manifest.decision_eligible_at, published


def canonical_comparison_result_bytes(result: RevisionComparisonResult) -> bytes:
    """Return deterministic full-detail result bytes after strict recomputation checks."""
    try:
        validated = RevisionComparisonResult.model_validate(
            result.model_dump(mode="python", warnings="error"), strict=True
        )
        return canonical_model_bytes(validated)
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise RevisionContractError("comparison result could not be canonicalized") from exc


def parse_comparison_result(payload: bytes) -> RevisionComparisonResult:
    """Parse full detail only when canonical bytes and all derived fields reconcile."""
    try:
        parsed = RevisionComparisonResult.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise RevisionContractError("comparison result content is invalid") from exc
    if canonical_comparison_result_bytes(parsed) != payload:
        raise RevisionContractError("comparison result content is not canonical")
    return parsed


def _validate_result_manifest_binding(
    manifest: RevisionComparisonManifest,
    result: RevisionComparisonResult,
    result_payload: bytes,
) -> None:
    """Reconcile every compact digest and identity to one canonical full result."""
    if (
        manifest.comparison_result_byte_count != len(result_payload)
        or manifest.comparison_result_sha256 != hashlib.sha256(result_payload).hexdigest().upper()
    ):
        raise RevisionContractError("comparison manifest does not bind exact result bytes")
    if (
        manifest.comparison_id != result.comparison_id
        or manifest.prior_snapshot != result.prior_snapshot
        or manifest.later_snapshot != result.later_snapshot
        or manifest.comparison_window != result.comparison_window
        or manifest.result_state is not result.result_state
        or manifest.numeric_annotation is not result.numeric_annotation
        or manifest.claim_ceiling != result.claim_ceiling
        or manifest.limitations != result.limitations
        or manifest.record_count != len(result.records)
        or manifest.extension_record_count != len(result.extensions)
        or manifest.structural_change_count != len(result.structural_changes)
        or manifest.instrument_window_status_summary_count
        != len(result.instrument_window_status_summaries)
    ):
        raise RevisionContractError("comparison manifest summary disagrees with full result")
    expected_digests = (
        digest_models(tuple(result.records)),
        digest_models(tuple(result.extensions)),
        digest_models(tuple(result.numeric_statistics)),
        digest_models(tuple(result.structural_changes)),
        digest_models(tuple(result.instrument_window_status_summaries)),
    )
    actual_digests = (
        manifest.records_sha256,
        manifest.extensions_sha256,
        manifest.numeric_statistics_sha256,
        manifest.structural_changes_sha256,
        manifest.instrument_window_status_summaries_sha256,
    )
    if actual_digests != expected_digests:
        raise RevisionContractError("comparison manifest component digests disagree with result")


def reconcile_revision_comparison_artifacts(
    contract: Phase4RevisionComparisonContract,
    *,
    manifest_payload: bytes,
    result_payload: bytes,
) -> RevisionComparisonArtifacts:
    """Round-trip canonical artifacts and reconcile contract, detail, and digests."""
    validated_contract = _strict_contract_copy(contract)
    manifest = parse_manifest(manifest_payload)
    result = parse_comparison_result(result_payload)
    if (
        manifest.contract_id != validated_contract.contract_id
        or result.prior_snapshot != validated_contract.prior_snapshot
        or result.later_snapshot != validated_contract.later_snapshot
        or result.comparison_window != validated_contract.comparison_window
    ):
        raise RevisionContractError("comparison artifacts do not match their contract")
    artifact_id = revision_comparison_artifact_identity(
        manifest.contract_id,
        manifest.comparison_id,
    )
    manifest_sha256 = hashlib.sha256(manifest_payload).hexdigest().upper()
    manifest_relative_path = (
        Path("data/gold/revision-evidence/comparisons")
        / artifact_id
        / f"comparison-manifest-{manifest_sha256}.json"
    ).as_posix()
    contract_payload = canonical_contract_bytes(validated_contract)
    return RevisionComparisonArtifacts(
        contract=validated_contract,
        contract_payload=contract_payload,
        contract_relative_path=manifest.contract_relative_path,
        result=result,
        result_payload=result_payload,
        result_relative_path=manifest.comparison_result_relative_path,
        manifest=manifest,
        manifest_payload=manifest_payload,
        manifest_relative_path=manifest_relative_path,
    )


def build_revision_comparison_artifacts(
    contract: Phase4RevisionComparisonContract,
    *,
    root: Path,
    permit: RevisionExecutionPermit,
) -> RevisionComparisonArtifacts:
    """Reload parents and retain one canonical result timestamped by their availability."""
    from mrie.revision.paired import compare_paired_revision_values

    try:
        validated_root = validate_project_root(root)
        validate_revision_execution_permit(
            permit,
            root=validated_root,
            contract=contract,
        )
        implementation_identity = require_revision_source_only_runtime(validated_root)
        contract = _strict_contract_copy(contract)
        policy, policy_sha256 = load_phase4_policy(validated_root)
        validate_contract_against_policy(contract, policy, policy_sha256)
        expected_runtime_binding = (
            implementation_identity,
            revision_configuration_fingerprint(validated_root),
            revision_dependency_lock_sha256(validated_root),
        )
        if (
            contract.implementation_identity,
            contract.configuration_fingerprint,
            contract.dependency_lock_sha256,
        ) != expected_runtime_binding:
            raise RevisionContractError(
                "comparison contract runtime implementation/configuration/lock binding differs"
            )
        (
            prior_inputs,
            prior_evidence,
            prior_eligible_at,
            prior_published,
        ) = _load_verified_revision_side(
            root=validated_root,
            lineage=contract.prior_snapshot,
            permit=permit,
        )
        (
            later_inputs,
            later_evidence,
            later_eligible_at,
            later_published,
        ) = _load_verified_revision_side(
            root=validated_root,
            lineage=contract.later_snapshot,
            permit=permit,
        )
        created_at = max(prior_eligible_at, later_eligible_at)
        bound = compare_paired_revision_values(
            prior_inputs,
            later_inputs,
            prior_evidence,
            later_evidence,
            policy,
            contract,
        )
    except RevisionContractError:
        raise
    except (MrieError, OSError, TypeError, ValueError) as exc:
        raise RevisionContractError(
            "comparison evidence could not be reloaded and recomputed safely"
        ) from exc

    result = bound.result
    contract_payload = canonical_contract_bytes(contract)
    contract_sha256 = hashlib.sha256(contract_payload).hexdigest().upper()
    result_payload = canonical_comparison_result_bytes(result)
    result_sha256 = hashlib.sha256(result_payload).hexdigest().upper()
    artifact_id = revision_comparison_artifact_identity(
        contract.contract_id,
        result.comparison_id,
    )
    result_relative_path = (
        Path("data/gold/revision-evidence/comparisons")
        / artifact_id
        / f"comparison-result-{result_sha256}.json"
    )
    contract_relative_path = (
        Path("data/gold/revision-evidence/comparisons")
        / artifact_id
        / f"comparison-contract-{contract_sha256}.json"
    )
    manifest = RevisionComparisonManifest.create(
        contract_id=contract.contract_id,
        comparison_id=result.comparison_id,
        prior_revision_values=RevisionValueArtifactReference(
            bundle_id=prior_published.bundle_id,
            snapshot=result.prior_snapshot,
            relative_path=prior_published.relative_path,
            content_sha256=prior_published.content_sha256,
            byte_count=prior_published.byte_count,
            record_count=prior_published.record_count,
        ),
        later_revision_values=RevisionValueArtifactReference(
            bundle_id=later_published.bundle_id,
            snapshot=result.later_snapshot,
            relative_path=later_published.relative_path,
            content_sha256=later_published.content_sha256,
            byte_count=later_published.byte_count,
            record_count=later_published.record_count,
        ),
        prior_snapshot=result.prior_snapshot,
        later_snapshot=result.later_snapshot,
        comparison_window=result.comparison_window,
        result_state=result.result_state,
        numeric_annotation=result.numeric_annotation,
        record_count=len(result.records),
        extension_record_count=len(result.extensions),
        structural_change_count=len(result.structural_changes),
        instrument_window_status_summary_count=len(result.instrument_window_status_summaries),
        contract_byte_count=len(contract_payload),
        contract_sha256=contract_sha256,
        contract_relative_path=contract_relative_path.as_posix(),
        comparison_result_byte_count=len(result_payload),
        comparison_result_sha256=result_sha256,
        comparison_result_relative_path=result_relative_path.as_posix(),
        records_sha256=digest_models(tuple(result.records)),
        extensions_sha256=digest_models(tuple(result.extensions)),
        numeric_statistics_sha256=digest_models(tuple(result.numeric_statistics)),
        structural_changes_sha256=digest_models(tuple(result.structural_changes)),
        instrument_window_status_summaries_sha256=digest_models(
            tuple(result.instrument_window_status_summaries)
        ),
        created_at=created_at,
    )
    manifest_payload = canonical_manifest_bytes(manifest)
    manifest_sha256 = hashlib.sha256(manifest_payload).hexdigest().upper()
    manifest_relative_path = (
        Path("data/gold/revision-evidence/comparisons")
        / artifact_id
        / f"comparison-manifest-{manifest_sha256}.json"
    )
    governed_directory = ensure_governed_directory(
        result_relative_path.parent,
        validated_root,
    )
    contract_path = governed_directory / contract_relative_path.name
    result_path = governed_directory / result_relative_path.name
    manifest_path = governed_directory / manifest_relative_path.name
    allowed_names = {contract_path.name, result_path.name, manifest_path.name}
    existing_names = {entry.name for entry in governed_directory.iterdir()}
    if not existing_names <= allowed_names or (
        manifest_path.name in existing_names
        and not {contract_path.name, result_path.name} <= existing_names
    ):
        raise RevisionContractError("comparison artifact lineage is ambiguous or incomplete")
    if contract_path.exists():
        retained_contract = safe_read_bytes(contract_path, validated_root)
        if retained_contract != contract_payload:
            raise RevisionContractError("retained comparison contract conflicts with recomputation")
    else:
        try:
            safe_write_new_bytes(contract_path, contract_payload, validated_root)
        except FileExistsError:
            retained_contract = safe_read_bytes(contract_path, validated_root)
            if retained_contract != contract_payload:
                raise RevisionContractError(
                    "retained comparison contract conflicts with recomputation"
                ) from None
    retained_contract = safe_read_bytes(contract_path, validated_root)
    if retained_contract != contract_payload:
        raise RevisionContractError("comparison contract changed during create-once verification")
    if result_path.exists():
        retained_result = safe_read_bytes(result_path, validated_root)
        if retained_result != result_payload:
            raise RevisionContractError("retained comparison result conflicts with recomputation")
    else:
        try:
            safe_write_new_bytes(result_path, result_payload, validated_root)
        except FileExistsError:
            retained_result = safe_read_bytes(result_path, validated_root)
            if retained_result != result_payload:
                raise RevisionContractError(
                    "retained comparison result conflicts with recomputation"
                ) from None
    retained_result = safe_read_bytes(result_path, validated_root)
    if retained_result != result_payload:
        raise RevisionContractError("comparison result changed during create-once verification")
    if manifest_path.exists():
        retained_manifest = safe_read_bytes(manifest_path, validated_root)
        if retained_manifest != manifest_payload:
            raise RevisionContractError("retained comparison manifest conflicts with recomputation")
    else:
        try:
            safe_write_new_bytes(manifest_path, manifest_payload, validated_root)
        except FileExistsError:
            retained_manifest = safe_read_bytes(manifest_path, validated_root)
            if retained_manifest != manifest_payload:
                raise RevisionContractError(
                    "retained comparison manifest conflicts with recomputation"
                ) from None
    retained_manifest = safe_read_bytes(manifest_path, validated_root)
    if retained_manifest != manifest_payload:
        raise RevisionContractError("comparison manifest changed during create-once verification")
    if {entry.name for entry in governed_directory.iterdir()} != allowed_names:
        raise RevisionContractError("comparison artifact lineage is ambiguous or incomplete")
    return RevisionComparisonArtifacts(
        contract=contract,
        contract_payload=retained_contract,
        contract_relative_path=contract_relative_path.as_posix(),
        result=result,
        result_payload=retained_result,
        result_relative_path=result_relative_path.as_posix(),
        manifest=manifest,
        manifest_payload=retained_manifest,
        manifest_relative_path=manifest_relative_path.as_posix(),
    )


def canonical_manifest_bytes(manifest: RevisionComparisonManifest) -> bytes:
    """Return deterministic comparison-manifest bytes after strict revalidation."""
    try:
        validated = RevisionComparisonManifest.model_validate(
            manifest.model_dump(mode="python", warnings="error"), strict=True
        )
        return canonical_model_bytes(validated)
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ) as exc:
        raise RevisionContractError("comparison manifest could not be canonicalized") from exc


def parse_manifest(payload: bytes) -> RevisionComparisonManifest:
    """Parse a comparison manifest only from its exact canonical bytes."""
    try:
        parsed = RevisionComparisonManifest.model_validate_json(payload, strict=False)
    except (ValidationError, ValueError) as exc:
        raise RevisionContractError("comparison manifest content is invalid") from exc
    if canonical_manifest_bytes(parsed) != payload:
        raise RevisionContractError("comparison manifest content is not canonical")
    return parsed
