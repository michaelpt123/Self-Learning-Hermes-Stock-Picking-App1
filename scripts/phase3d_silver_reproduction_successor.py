"""Compact, inert-until-authorized Phase 3D silver reproduction entry.

The public controller is standard-library-only.  It validates one closed plan,
creates a fresh run-specific environment, installs the accepted hash-locked
dependencies, builds and installs an exact source snapshot, and invokes the
private worker in this same file.  The worker lazily imports MRIE only after
the controller and worker plans have been verified.

This file grants no execution authority.  In particular, its presence does not
authorize an outside-root Python runtime, dependency download, protected data
access, or canonical output creation.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.machinery
import json
import os
import re
import secrets
import shutil
import socket
import stat
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path, PurePosixPath
from typing import BinaryIO, Final, Mapping, NoReturn, Sequence

AUTHORIZED_ROOT: Final = Path(r"C:\Projects\Market Rotation Intelligence Engine")
BASELINE_COMMIT: Final = "f67f24d4e8f5feb11f6972d428e8ed30fbf9d349"
BASELINE_TREE: Final = "8168820e6295a2561d8ad18110b685b365b891c0"
ENTRY_RELATIVE: Final = Path("scripts/phase3d_silver_reproduction_successor.py")
SOURCE_MANIFEST_RELATIVE: Final = Path(
    "docs/manifests/phase3d_reproduction_source_manifest.v1.json"
)
LOCK_RELATIVE: Final = Path("requirements.lock")
LOCK_BYTES: Final = 133_394
LOCK_SHA256: Final = "7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E"
CONFIG_RELATIVE: Final = Path("config/base.yaml")
CONFIG_BYTES: Final = 1_345
CONFIG_SHA256: Final = "AA20362D09DBB230008C10F8DD6C1BDD079093D03EB3CE41001A0B13095B227B"
SPEC_RELATIVE: Final = Path("docs/PHASE_3_SPECIFICATION.md")
SPEC_BYTES: Final = 18_560
SPEC_SHA256: Final = "2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112"
RAW_SNAPSHOT_ID: Final = "snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
RAW_MANIFEST_SHA256: Final = "4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1"
RAW_FILE_COUNT: Final = 62
RAW_BYTE_TOTAL: Final = 918_622
RAW_AGGREGATE_SHA256: Final = "E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B"
ACCEPTED_SILVER_SNAPSHOT_ID: Final = (
    "silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943"
)
ACCEPTED_SILVER_MANIFEST_SHA256: Final = (
    "0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986"
)
ACCEPTED_SILVER_PARTITION_BYTES: Final = 2_425_116
ACCEPTED_SILVER_PARTITION_SHA256: Final = (
    "C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222"
)
ACCEPTED_RECORD_COUNT: Final = 45_729
SOURCE_MANIFEST_BYTES: Final = 9_108
SOURCE_MANIFEST_SHA256: Final = "EE9B0E4335109D3C96840E5AF5F602F1B80EC6BF6386F8276A1EBEA09794781E"
SOURCE_FILE_COUNT: Final = 54
SOURCE_BYTE_TOTAL: Final = 3_153_268
SOURCE_FILES_SHA256: Final = "2293FEE66ABAAFCA1648A4DEA53C8EF9E4983094BE0BC7BDAD69E583C04F0AE4"
REHEARSAL_RECORD_COUNT: Final = 92

PUBLIC_MODE: Final = "AUTHORIZED_REHEARSAL_THEN_REPRODUCTION"
FILESYSTEM_ASSURANCE_VALUES: Final = ("USER_ACCEPTED_REDUCED_ASSURANCE_ONE_RUN",)
ACTION_ID_RE: Final = re.compile(r"^[0-9a-f]{32}$")
REPRODUCTION_ID_RE: Final = re.compile(r"^[a-z0-9][a-z0-9-]{7,63}$")
SHA256_RE: Final = re.compile(r"^[0-9A-F]{64}$")
MAX_PLAN_BYTES: Final = 262_144
MAX_SOURCE_MANIFEST_BYTES: Final = 262_144
MAX_CAPTURE_BYTES: Final = 8_388_608
MIN_DEADLINE_SECONDS: Final = 300
MAX_DEADLINE_SECONDS: Final = 7_200
ALLOWED_INDEX_URL: Final = "https://pypi.org/simple"
ALLOWED_NETWORK_HOSTS: Final = ["pypi.org", "files.pythonhosted.org"]
HARD_EXCLUSIONS: Final = [
    "CANONICAL_DOT_VENV",
    "CANONICAL_DATA_GOLD_AND_GOLD_ARTIFACTS",
    "ANALYTICAL_REPORT_OUTPUT",
    "LIVE_MARKET_DATA",
    "BROKERAGE",
    "PRIVATE_ACCOUNT",
    "CREDENTIAL",
    "EXCLUDED_SHORTCUT",
    "PHASE4",
]

ROW_VOLATILE_FIELDS: Final = ("created_at", "processing_time", "run_id")
MANIFEST_VOLATILE_FIELDS: Final = (
    "code_identity",
    "configuration_fingerprint",
    "created_at",
    "quality_manifest_id",
    "run_id",
)
PARTITION_VOLATILE_FIELDS: Final = ("byte_count", "path", "sha256")
QUALITY_VOLATILE_FIELDS: Final = ("evaluated_at", "quality_manifest_id", "run_id")
RUN_VOLATILE_FIELDS: Final = (
    "completed_at",
    "code_identity",
    "configuration_fingerprint",
    "created_at",
    "run_id",
    "started_at",
)

PLAN_KEYS: Final = (
    "schema",
    "action_id",
    "mode",
    "reproduction_id",
    "authority",
    "accepted_at_utc",
    "expires_at_utc",
    "launch_consumption",
    "entrypoint",
    "runtime",
    "source_manifest",
    "dependency_lock",
    "config_base",
    "phase3_spec",
    "inputs",
    "scratch_root",
    "rehearsal_output_root",
    "output_root",
    "terminal_path",
    "deadline_seconds",
    "capture_limit_bytes",
    "filesystem_assurance",
    "network",
    "hard_exclusions",
)
IDENTITY_KEYS: Final = ("path", "utf8_bytes", "sha256")
RUNTIME_KEYS: Final = (
    "base_python_path",
    "base_python_bytes",
    "base_python_sha256",
    "implementation",
    "version",
)
INPUT_KEYS: Final = (
    "raw_snapshot_id",
    "raw_manifest_sha256",
    "raw_file_count",
    "raw_byte_total",
    "raw_aggregate_sha256",
    "accepted_silver_snapshot_id",
    "accepted_silver_manifest_sha256",
    "accepted_silver_partition_bytes",
    "accepted_silver_partition_sha256",
    "accepted_record_count",
)
NETWORK_KEYS: Final = (
    "index_url",
    "intended_hosts",
    "require_hashes",
    "fallback",
    "egress_enforcement",
    "redirect_enforcement",
)
SOURCE_MANIFEST_KEYS: Final = (
    "schema",
    "baseline_commit",
    "baseline_tree",
    "created_at_utc",
    "files",
    "file_count",
    "total_bytes",
    "files_sha256",
)
SOURCE_FILE_KEYS: Final = ("path", "bytes", "sha256")
LAUNCH_CONSUMPTION_KEYS: Final = (
    "schema",
    "action_id",
    "mode",
    "consumed_at_utc",
    "consumption_point",
    "automatic_retry",
)
WORKER_PLAN_KEYS: Final = (
    "schema",
    "action_id",
    "controller_pid",
    "controller_nonce",
    "authority_plan_path",
    "authority_plan_sha256",
    "authority_consumption",
    "lease",
    "static_inputs",
    "runtime_python",
    "runtime_python_bytes",
    "runtime_python_sha256",
    "source_inventory",
    "installed_source",
    "wheel",
    "controller_commands",
    "worker_result_path",
    "deadline_epoch_seconds",
)
WORKER_RESULT_KEYS: Final = (
    "schema",
    "action_id",
    "mode",
    "reproduction_id",
    "status",
    "stage",
    "reason_code",
    "authority_disposition",
    "rehearsal",
    "live_reproduction",
    "reference_before",
    "reference_after",
    "hard_exclusions",
    "failure_material_disposition",
    "retry_disposition",
    "started_at_utc",
    "completed_at_utc",
)
REHEARSAL_RESULT_KEYS: Final = (
    "status",
    "record_count",
    "accepted_verification",
    "reproduced_verification",
    "stable_equivalence",
)
LIVE_RESULT_KEYS: Final = (
    "status",
    "output_directory",
    "snapshot_id",
    "manifest_sha256",
    "partition_sha256",
    "record_count",
    "quality_state",
    "verification",
    "stable_equivalence",
)
SILVER_VERIFICATION_KEYS: Final = (
    "snapshot_id",
    "status",
    "partition_count",
    "record_count",
    "findings",
)
STABLE_EQUIVALENCE_KEYS: Final = (
    "result",
    "schema_equal",
    "stable_rows_equal",
    "stable_manifest_equal",
    "quality_decisions_equal",
    "run_decisions_equal",
    "coverage_equal",
    "parent_raw_identity_equal",
    "record_count",
    "accepted_stable_row_sha256",
    "reproduced_stable_row_sha256",
    "accepted_stable_manifest_sha256",
    "reproduced_stable_manifest_sha256",
    "accepted_stable_quality_sha256",
    "reproduced_stable_quality_sha256",
    "accepted_stable_run_sha256",
    "reproduced_stable_run_sha256",
    "accepted_manifest_sha256",
    "reproduced_manifest_sha256",
    "accepted_quality_manifest_sha256",
    "reproduced_quality_manifest_sha256",
    "accepted_run_manifest_sha256",
    "reproduced_run_manifest_sha256",
    "accepted_partition_sha256",
    "reproduced_partition_sha256",
    "accepted_partition_bytes",
    "reproduced_partition_bytes",
    "physical_partition_hashes_equal",
    "row_volatile_fields",
    "manifest_volatile_fields",
    "partition_volatile_fields",
    "quality_volatile_fields",
    "run_volatile_fields",
)
REFERENCE_KEYS: Final = ("raw", "silver")
RAW_REFERENCE_KEYS: Final = ("file_count", "byte_total", "aggregate_sha256")
SILVER_REFERENCE_KEYS: Final = (
    "manifest_sha256",
    "quality_manifest_sha256",
    "run_manifest_sha256",
    "partition_bytes",
    "partition_sha256",
    "record_count",
    "schema_sha256",
)
TERMINAL_KEYS: Final = (
    "schema",
    "action_id",
    "mode",
    "reproduction_id",
    "status",
    "stage",
    "reason_code",
    "authority_disposition",
    "worker_returncode",
    "worker_result",
    "controller_commands",
    "output_disposition",
    "failure_material_disposition",
    "cleanup_disposition",
    "retry_disposition",
    "assurance_disclosures",
    "completed_at_utc",
)


class ReproductionFault(RuntimeError):
    """Closed, nonsecret refusal used by controller and worker."""

    def __init__(
        self,
        code: str,
        stage: str,
        message: str,
        *,
        authority_consumed: bool = False,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.stage = stage
        self.authority_consumed = authority_consumed


@dataclass(frozen=True, slots=True)
class CommandResult:
    label: str
    argv: tuple[str, ...]
    returncode: int
    termination: str
    stdout_path: str
    stdout_sha256: str
    stderr_path: str
    stderr_sha256: str
    stdout_bytes: int
    stderr_bytes: int
    capture_handles_closed: bool
    elapsed_seconds: float


def _fault(code: str, stage: str, message: str, *, consumed: bool = False) -> NoReturn:
    raise ReproductionFault(code, stage, message, authority_consumed=consumed)


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest().upper()


def _canonical_json_bytes(value: object, *, final_lf: bool = True) -> bytes:
    try:
        payload = json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ReproductionFault("JSON_CANONICALIZATION_REFUSED", "SERIALIZE", str(exc)) from exc
    return payload + (b"\n" if final_lf else b"")


def _closed_object(value: object, keys: Sequence[str], *, label: str) -> dict[str, object]:
    if (
        not isinstance(value, dict)
        or len(value) != len(keys)
        or set(value) != set(keys)
    ):
        _fault("CLOSED_OBJECT_REFUSED", "PLAN", f"{label} fields are not exact")
    return value


def _exact_int(value: object, *, minimum: int, maximum: int, label: str) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        _fault("INTEGER_BOUND_REFUSED", "PLAN", f"{label} is outside its exact bounds")
    return value


def _exact_string(value: object, *, label: str, maximum: int = 4096) -> str:
    if not isinstance(value, str) or not value or len(value) > maximum:
        _fault("STRING_BOUND_REFUSED", "PLAN", f"{label} is invalid")
    return value


def _parse_utc(value: object, *, label: str) -> datetime:
    text = _exact_string(value, label=label, maximum=32)
    if not text.endswith("Z"):
        _fault("UTC_TIME_REFUSED", "PLAN", f"{label} must end in Z")
    try:
        parsed = datetime.fromisoformat(text[:-1] + "+00:00")
    except ValueError as exc:
        raise ReproductionFault("UTC_TIME_REFUSED", "PLAN", f"{label} is invalid") from exc
    return parsed.astimezone(UTC)


def _inside(root: Path, candidate: Path) -> bool:
    try:
        candidate.relative_to(root)
    except ValueError:
        return False
    return True


def _is_reparse(details: os.stat_result) -> bool:
    attributes = getattr(details, "st_file_attributes", 0)
    reparse = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(details.st_mode) or bool(attributes & reparse)


def _inspect_in_root_chain(path: Path, *, label: str) -> None:
    absolute = Path(os.path.abspath(path))
    if not _inside(AUTHORIZED_ROOT, absolute):
        _fault("PATH_ESCAPE_REFUSED", "PATH", f"{label} escapes the project root")
    current = AUTHORIZED_ROOT
    try:
        root_details = os.lstat(current)
    except OSError as exc:
        raise ReproductionFault("ROOT_OBSERVATION_REFUSED", "PATH", "project root unavailable") from exc
    if _is_reparse(root_details) or not stat.S_ISDIR(root_details.st_mode):
        _fault("ROOT_TYPE_REFUSED", "PATH", "project root is not a regular directory")
    for part in absolute.relative_to(AUTHORIZED_ROOT).parts:
        current /= part
        try:
            details = os.lstat(current)
        except FileNotFoundError:
            break
        except OSError as exc:
            raise ReproductionFault("PATH_OBSERVATION_REFUSED", "PATH", f"{label} unavailable") from exc
        if _is_reparse(details):
            _fault("REPARSE_PATH_REFUSED", "PATH", f"{label} traverses a reparse point")
        if current != absolute and not stat.S_ISDIR(details.st_mode):
            _fault("PATH_COMPONENT_TYPE_REFUSED", "PATH", f"{label} has a non-directory ancestor")


def _inspect_external_file_chain(path: Path, *, label: str) -> None:
    absolute = Path(os.path.abspath(path))
    if not absolute.is_absolute():
        _fault("EXTERNAL_PATH_REFUSED", "PATH", f"{label} is not absolute")
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current /= part
        try:
            details = os.lstat(current)
        except OSError as exc:
            raise ReproductionFault(
                "EXTERNAL_PATH_OBSERVATION_REFUSED",
                "PATH",
                f"{label} unavailable",
                authority_consumed=True,
            ) from exc
        if _is_reparse(details):
            _fault("EXTERNAL_REPARSE_REFUSED", "PATH", f"{label} traverses a reparse point", consumed=True)
        if current != absolute and not stat.S_ISDIR(details.st_mode):
            _fault("EXTERNAL_PATH_TYPE_REFUSED", "PATH", f"{label} ancestor is not a directory", consumed=True)


def _rooted(relative: object, *, label: str, inspect: bool = True) -> Path:
    text = _exact_string(relative, label=label)
    if "\\" in text or text.startswith("/") or ":" in text:
        _fault("PATH_GRAMMAR_REFUSED", "PLAN", f"{label} is not a project-relative POSIX path")
    posix = PurePosixPath(text)
    if (
        posix.is_absolute()
        or posix.as_posix() != text
        or any(part in {"", ".", ".."} for part in posix.parts)
    ):
        _fault("PATH_GRAMMAR_REFUSED", "PLAN", f"{label} is not canonical")
    path = Path(os.path.abspath(AUTHORIZED_ROOT.joinpath(*posix.parts)))
    if not _inside(AUTHORIZED_ROOT, path):
        _fault("PATH_ESCAPE_REFUSED", "PLAN", f"{label} escapes the project root")
    if inspect:
        _inspect_in_root_chain(path, label=label)
    return path


def _require_regular(
    path: Path,
    *,
    maximum: int,
    label: str,
    minimum: int = 1,
    governed_root: Path | None = AUTHORIZED_ROOT,
) -> os.stat_result:
    if governed_root is not None:
        if not _inside(governed_root, Path(os.path.abspath(path))):
            _fault("FILE_ESCAPE_REFUSED", "READ", f"{label} escapes its governed root")
        _inspect_in_root_chain(path, label=label)
    else:
        _inspect_external_file_chain(path, label=label)
    try:
        details = os.lstat(path)
    except OSError as exc:
        raise ReproductionFault("FILE_OBSERVATION_REFUSED", "READ", f"{label} is unavailable") from exc
    if (
        not stat.S_ISREG(details.st_mode)
        or _is_reparse(details)
        or details.st_nlink != 1
        or not minimum <= details.st_size <= maximum
    ):
        _fault("FILE_TYPE_OR_BOUND_REFUSED", "READ", f"{label} is not an eligible regular file")
    return details


def _read_exact_file(
    path: Path,
    *,
    maximum: int,
    label: str,
    expected_bytes: int | None = None,
    expected_sha256: str | None = None,
    minimum: int = 1,
    governed_root: Path | None = AUTHORIZED_ROOT,
) -> bytes:
    before = _require_regular(
        path,
        maximum=maximum,
        label=label,
        minimum=minimum,
        governed_root=governed_root,
    )
    try:
        with path.open("rb") as handle:
            payload = handle.read(maximum + 1)
            after_handle = os.fstat(handle.fileno())
    except OSError as exc:
        raise ReproductionFault("FILE_READ_REFUSED", "READ", f"{label} could not be read") from exc
    after = _require_regular(
        path,
        maximum=maximum,
        label=label,
        minimum=minimum,
        governed_root=governed_root,
    )
    if (
        len(payload) > maximum
        or before.st_dev != after_handle.st_dev
        or before.st_ino != after_handle.st_ino
        or before.st_size != after_handle.st_size
        or before.st_dev != after.st_dev
        or before.st_ino != after.st_ino
        or before.st_size != after.st_size
    ):
        _fault("FILE_DRIFT_REFUSED", "READ", f"{label} changed during read")
    if expected_bytes is not None and len(payload) != expected_bytes:
        _fault("FILE_SIZE_REFUSED", "READ", f"{label} byte count differs")
    if expected_sha256 is not None and _sha256(payload) != expected_sha256:
        _fault("FILE_HASH_REFUSED", "READ", f"{label} SHA-256 differs")
    return payload


def _write_new(path: Path, payload: bytes, *, label: str) -> dict[str, object]:
    if not _inside(AUTHORIZED_ROOT, Path(os.path.abspath(path))):
        _fault("WRITE_ESCAPE_REFUSED", "WRITE", f"{label} escapes the authorized root")
    _inspect_in_root_chain(path, label=label)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        _inspect_in_root_chain(path.parent, label=f"{label}.parent")
        with path.open("xb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError as exc:
        raise ReproductionFault("CREATE_ONCE_COLLISION", "WRITE", f"{label} already exists") from exc
    except OSError as exc:
        raise ReproductionFault("CREATE_ONCE_WRITE_REFUSED", "WRITE", f"{label} failed") from exc
    reread = _read_exact_file(
        path,
        maximum=max(len(payload), 1),
        label=label,
        expected_bytes=len(payload),
        expected_sha256=_sha256(payload),
        minimum=0 if not payload else 1,
    )
    return {"path": path.relative_to(AUTHORIZED_ROOT).as_posix(), "bytes": len(reread), "sha256": _sha256(reread)}


def _publish_terminal(path: Path, payload: bytes, *, label: str) -> dict[str, object]:
    if os.name != "nt":
        _fault(
            "TERMINAL_PLATFORM_REFUSED",
            "TERMINAL",
            "terminal publication is Windows-bound",
            consumed=True,
        )
    pending = path.with_name(f"{path.name}.pending")
    _write_new(pending, payload, label=f"{label}.pending")
    if os.path.lexists(path):
        _fault(
            "TERMINAL_COLLISION",
            "TERMINAL",
            f"{label} already exists",
            consumed=True,
        )
    try:
        os.rename(pending, path)
    except OSError as exc:
        raise ReproductionFault(
            "TERMINAL_ATOMIC_PUBLICATION_REFUSED",
            "TERMINAL",
            f"{label} atomic publication failed",
            authority_consumed=True,
        ) from exc
    reread = _read_exact_file(
        path,
        maximum=max(len(payload), 1),
        label=label,
        expected_bytes=len(payload),
        expected_sha256=_sha256(payload),
        minimum=0 if not payload else 1,
    )
    return {
        "path": path.relative_to(AUTHORIZED_ROOT).as_posix(),
        "bytes": len(reread),
        "sha256": _sha256(reread),
    }


def _load_json(
    path: Path,
    *,
    maximum: int,
    label: str,
    expected_sha256: str | None = None,
) -> tuple[dict[str, object], bytes]:
    payload = _read_exact_file(
        path,
        maximum=maximum,
        label=label,
        expected_sha256=expected_sha256,
    )
    def no_duplicate_members(pairs: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, item in pairs:
            if key in result:
                raise ValueError("duplicate JSON member")
            result[key] = item
        return result

    try:
        if payload.startswith(b"\xef\xbb\xbf") or b"\r" in payload or not payload.endswith(b"\n"):
            _fault("JSON_BYTE_PROFILE_REFUSED", "READ", f"{label} is not strict UTF-8/LF")
        value = json.loads(payload, object_pairs_hook=no_duplicate_members)
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ReproductionFault("JSON_PARSE_REFUSED", "READ", f"{label} is invalid") from exc
    if not isinstance(value, dict):
        _fault("JSON_OBJECT_REFUSED", "READ", f"{label} is not an object")
    return value, payload


def _validate_identity(value: object, *, label: str) -> dict[str, object]:
    item = _closed_object(value, IDENTITY_KEYS, label=label)
    _rooted(item["path"], label=f"{label}.path")
    _exact_int(item["utf8_bytes"], minimum=1, maximum=50_000_000, label=f"{label}.utf8_bytes")
    digest = _exact_string(item["sha256"], label=f"{label}.sha256", maximum=64)
    if SHA256_RE.fullmatch(digest) is None:
        _fault("SHA256_REFUSED", "PLAN", f"{label}.sha256 is invalid")
    return item


def _validate_plan(value: object, *, expected_mode: str) -> dict[str, object]:
    plan = _closed_object(value, PLAN_KEYS, label="plan")
    if plan["schema"] != "mrie.phase3d.silver_reproduction_successor.plan.v2":
        _fault("PLAN_SCHEMA_REFUSED", "PLAN", "plan schema is not exact")
    if plan["mode"] != expected_mode or expected_mode != PUBLIC_MODE:
        _fault("PLAN_MODE_REFUSED", "PLAN", "plan mode is not exact")
    action_id = _exact_string(plan["action_id"], label="action_id", maximum=32)
    reproduction_id = _exact_string(plan["reproduction_id"], label="reproduction_id", maximum=64)
    if ACTION_ID_RE.fullmatch(action_id) is None or REPRODUCTION_ID_RE.fullmatch(reproduction_id) is None:
        _fault("IDENTIFIER_REFUSED", "PLAN", "action or reproduction identifier is invalid")
    if plan["authority"] != "DIRECT_USER_MEANINGFUL_PHASE3_ONE_SHOT_AUTHORITY":
        _fault("AUTHORITY_LABEL_REFUSED", "PLAN", "authority label is not exact")
    deadline_seconds = _exact_int(
        plan["deadline_seconds"],
        minimum=MIN_DEADLINE_SECONDS,
        maximum=MAX_DEADLINE_SECONDS,
        label="deadline_seconds",
    )
    _exact_int(
        plan["capture_limit_bytes"],
        minimum=65_536,
        maximum=MAX_CAPTURE_BYTES,
        label="capture_limit_bytes",
    )
    accepted = _parse_utc(plan["accepted_at_utc"], label="accepted_at_utc")
    expires = _parse_utc(plan["expires_at_utc"], label="expires_at_utc")
    now = datetime.now(UTC)
    if (
        not accepted <= now < expires
        or expires - accepted > timedelta(hours=12)
        or expires - now < timedelta(seconds=deadline_seconds)
    ):
        _fault("AUTHORITY_WINDOW_REFUSED", "PLAN", "authority window is not current and bounded")
    for key in (
        "launch_consumption",
        "entrypoint",
        "source_manifest",
        "dependency_lock",
        "config_base",
        "phase3_spec",
    ):
        _validate_identity(plan[key], label=key)
    runtime = _closed_object(plan["runtime"], RUNTIME_KEYS, label="runtime")
    runtime_path = Path(_exact_string(runtime["base_python_path"], label="base_python_path"))
    runtime_absolute = Path(os.path.abspath(runtime_path))
    try:
        runtime_resolved = runtime_path.resolve(strict=True)
    except OSError as exc:
        raise ReproductionFault(
            "BASE_RUNTIME_CANONICAL_PATH_REFUSED",
            "PLAN",
            "base runtime canonical path is unavailable",
            authority_consumed=True,
        ) from exc
    if (
        not runtime_path.is_absolute()
        or runtime_path != runtime_absolute
        or runtime_path != runtime_resolved
        or _inside(AUTHORIZED_ROOT, runtime_resolved)
        or runtime_path.name.casefold() != "python.exe"
        or any(part.casefold() == ".venv" for part in runtime_resolved.parts)
    ):
        _fault("BASE_RUNTIME_REFUSED", "PLAN", "base runtime is not exact or uses canonical .venv")
    _exact_int(runtime["base_python_bytes"], minimum=1, maximum=100_000_000, label="base_python_bytes")
    if SHA256_RE.fullmatch(
        _exact_string(
            runtime["base_python_sha256"],
            label="base_python_sha256",
            maximum=64,
        )
    ) is None:
        _fault("BASE_RUNTIME_HASH_REFUSED", "PLAN", "base runtime SHA-256 is invalid")
    if runtime["implementation"] != "CPython" or runtime["version"] != "3.12":
        _fault("BASE_RUNTIME_VERSION_REFUSED", "PLAN", "base runtime must be CPython 3.12")
    if (
        sys.implementation.name != "cpython"
        or sys.version_info[:2] != (3, 12)
        or sys.flags.isolated != 1
        or sys.flags.no_site != 1
        or sys.flags.no_user_site != 1
    ):
        _fault(
            "CALLER_RUNTIME_VERSION_REFUSED",
            "PLAN",
            "caller is not isolated no-site CPython 3.12",
        )
    inputs = _closed_object(plan["inputs"], INPUT_KEYS, label="inputs")
    exact_inputs = {
        "raw_snapshot_id": RAW_SNAPSHOT_ID,
        "raw_manifest_sha256": RAW_MANIFEST_SHA256,
        "raw_file_count": RAW_FILE_COUNT,
        "raw_byte_total": RAW_BYTE_TOTAL,
        "raw_aggregate_sha256": RAW_AGGREGATE_SHA256,
        "accepted_silver_snapshot_id": ACCEPTED_SILVER_SNAPSHOT_ID,
        "accepted_silver_manifest_sha256": ACCEPTED_SILVER_MANIFEST_SHA256,
        "accepted_silver_partition_bytes": ACCEPTED_SILVER_PARTITION_BYTES,
        "accepted_silver_partition_sha256": ACCEPTED_SILVER_PARTITION_SHA256,
        "accepted_record_count": ACCEPTED_RECORD_COUNT,
    }
    if inputs != exact_inputs:
        _fault("INPUT_BINDING_REFUSED", "PLAN", "accepted input bindings differ")
    scratch = _rooted(plan["scratch_root"], label="scratch_root")
    rehearsal_output = _rooted(
        plan["rehearsal_output_root"],
        label="rehearsal_output_root",
    )
    output = _rooted(plan["output_root"], label="output_root", inspect=False)
    terminal = _rooted(plan["terminal_path"], label="terminal_path")
    exact_scratch = AUTHORIZED_ROOT / "build" / "phase3d-reproduction-successor" / action_id
    if scratch != exact_scratch:
        _fault("SCRATCH_PATH_REFUSED", "PLAN", "scratch root is not action-bound")
    expected_rehearsal = (
        scratch
        / "rehearsal-project"
        / "data"
        / "silver"
        / "reproductions"
        / reproduction_id
    )
    expected_output = AUTHORIZED_ROOT / "data" / "silver" / "reproductions" / reproduction_id
    if rehearsal_output != expected_rehearsal:
        _fault("REHEARSAL_OUTPUT_PATH_REFUSED", "PLAN", "rehearsal output is not action-bound")
    if output != expected_output:
        _fault("OUTPUT_PATH_REFUSED", "PLAN", "output root is not mode-bound")
    expected_terminal = (
        AUTHORIZED_ROOT
        / "reports"
        / "phase3d-reproduction-authorities"
        / f"{action_id}.terminal.json"
    )
    if terminal != expected_terminal:
        _fault("TERMINAL_PATH_REFUSED", "PLAN", "terminal path is not action-bound")
    if plan["filesystem_assurance"] not in FILESYSTEM_ASSURANCE_VALUES:
        _fault("FILESYSTEM_ASSURANCE_REFUSED", "PLAN", "filesystem assurance choice is invalid")
    network = _closed_object(plan["network"], NETWORK_KEYS, label="network")
    if network != {
        "index_url": ALLOWED_INDEX_URL,
        "intended_hosts": ALLOWED_NETWORK_HOSTS,
        "require_hashes": True,
        "fallback": "PROHIBITED",
        "egress_enforcement": "APPLICATION_DECLARED_ONLY__NO_INDEPENDENT_NETWORK_CONTAINMENT",
        "redirect_enforcement": "NOT_PROVIDED",
    } or type(network["require_hashes"]) is not bool:
        _fault("NETWORK_BOUNDARY_REFUSED", "PLAN", "network boundary is not exact")
    if plan["hard_exclusions"] != HARD_EXCLUSIONS:
        _fault("HARD_EXCLUSIONS_REFUSED", "PLAN", "hard exclusions differ")
    return plan


def _verify_launch_consumption(plan: Mapping[str, object]) -> dict[str, object]:
    binding = plan["launch_consumption"]
    assert isinstance(binding, dict)
    expected_path = _rooted(
        f"reports/phase3d-reproduction-authorities/{plan['action_id']}.consumed.json",
        label="launch_consumption_path",
    )
    bound_path = _rooted(binding["path"], label="launch_consumption.path")
    if bound_path != expected_path:
        _fault(
            "LAUNCH_CONSUMPTION_PATH_REFUSED",
            "AUTHORITY",
            "launch consumption path differs",
            consumed=True,
        )
    value, payload = _load_json(
        bound_path,
        maximum=100_000,
        label="launch_consumption",
        expected_sha256=str(binding["sha256"]),
    )
    record = _closed_object(
        value,
        LAUNCH_CONSUMPTION_KEYS,
        label="launch_consumption",
    )
    consumed_at = _parse_utc(record["consumed_at_utc"], label="consumed_at_utc")
    if (
        len(payload) != binding["utf8_bytes"]
        or record["schema"]
        != "mrie.phase3d.silver_reproduction_successor.launch_consumption.v1"
        or record["action_id"] != plan["action_id"]
        or record["mode"] != PUBLIC_MODE
        or record["consumption_point"]
        != "BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT"
        or record["automatic_retry"] is not False
        or consumed_at < _parse_utc(plan["accepted_at_utc"], label="accepted_at_utc")
        or consumed_at > datetime.now(UTC)
    ):
        _fault(
            "LAUNCH_CONSUMPTION_REFUSED",
            "AUTHORITY",
            "launch consumption record differs",
            consumed=True,
        )
    return {
        "path": binding["path"],
        "bytes": len(payload),
        "sha256": _sha256(payload),
    }


def _verify_static_identities(plan: Mapping[str, object]) -> dict[str, object]:
    verified: dict[str, object] = {}
    bindings = {
        "entrypoint": (ENTRY_RELATIVE, None, None, 5_000_000),
        "source_manifest": (
            SOURCE_MANIFEST_RELATIVE,
            SOURCE_MANIFEST_BYTES,
            SOURCE_MANIFEST_SHA256,
            MAX_SOURCE_MANIFEST_BYTES,
        ),
        "dependency_lock": (LOCK_RELATIVE, LOCK_BYTES, LOCK_SHA256, 1_000_000),
        "config_base": (CONFIG_RELATIVE, CONFIG_BYTES, CONFIG_SHA256, 100_000),
        "phase3_spec": (SPEC_RELATIVE, SPEC_BYTES, SPEC_SHA256, 1_000_000),
    }
    for key, (relative, fixed_bytes, fixed_hash, maximum) in bindings.items():
        item = plan[key]
        if not isinstance(item, dict) or item["path"] != relative.as_posix():
            _fault("IDENTITY_PATH_REFUSED", "PREFLIGHT", f"{key} path differs")
        expected_bytes = fixed_bytes if fixed_bytes is not None else item["utf8_bytes"]
        expected_hash = fixed_hash if fixed_hash is not None else item["sha256"]
        payload = _read_exact_file(
            AUTHORIZED_ROOT / relative,
            maximum=maximum,
            label=key,
            expected_bytes=expected_bytes,
            expected_sha256=expected_hash,
        )
        if len(payload) != item["utf8_bytes"] or _sha256(payload) != item["sha256"]:
            _fault("IDENTITY_BINDING_REFUSED", "PREFLIGHT", f"{key} plan binding differs")
        verified[key] = {"bytes": len(payload), "sha256": _sha256(payload)}
    return verified


def _verify_runtime_identity(
    plan: Mapping[str, object],
    *,
    require_caller: bool = True,
) -> dict[str, object]:
    runtime = plan["runtime"]
    assert isinstance(runtime, dict)
    runtime_path = Path(str(runtime["base_python_path"]))
    runtime_payload = _read_exact_file(
        runtime_path,
        maximum=100_000_000,
        label="base_python",
        expected_bytes=int(runtime["base_python_bytes"]),
        expected_sha256=str(runtime["base_python_sha256"]),
        governed_root=None,
    )
    if require_caller and Path(sys.executable).resolve() != runtime_path.resolve():
        _fault("CALLER_RUNTIME_REFUSED", "PREFLIGHT", "controller was not started by bound base Python")
    return {"bytes": len(runtime_payload), "sha256": _sha256(runtime_payload)}


def _load_source_manifest(plan: Mapping[str, object]) -> tuple[dict[str, object], bytes]:
    binding = plan["source_manifest"]
    assert isinstance(binding, dict)
    value, payload = _load_json(
        AUTHORIZED_ROOT / SOURCE_MANIFEST_RELATIVE,
        maximum=MAX_SOURCE_MANIFEST_BYTES,
        label="source_manifest",
        expected_sha256=SOURCE_MANIFEST_SHA256,
    )
    manifest = _closed_object(value, SOURCE_MANIFEST_KEYS, label="source_manifest")
    if (
        manifest["schema"] != "mrie.phase3d.reproduction_source_manifest.v1"
        or manifest["baseline_commit"] != BASELINE_COMMIT
        or manifest["baseline_tree"] != BASELINE_TREE
        or binding["utf8_bytes"] != SOURCE_MANIFEST_BYTES
        or binding["sha256"] != SOURCE_MANIFEST_SHA256
    ):
        _fault("SOURCE_MANIFEST_BINDING_REFUSED", "PREFLIGHT", "source manifest baseline differs")
    files = manifest["files"]
    if not isinstance(files, list) or not files:
        _fault("SOURCE_MANIFEST_FILES_REFUSED", "PREFLIGHT", "source file set is empty")
    if manifest["file_count"] != len(files) or len(files) != SOURCE_FILE_COUNT:
        _fault("SOURCE_MANIFEST_COUNT_REFUSED", "PREFLIGHT", "source file count differs")
    total = 0
    prior = ""
    for item in files:
        row = _closed_object(item, SOURCE_FILE_KEYS, label="source_file")
        rel = _exact_string(row["path"], label="source_file.path")
        if rel <= prior or not (
            rel in {"README.md", "pyproject.toml"} or rel.startswith("src/mrie/")
        ):
            _fault("SOURCE_FILE_PATH_REFUSED", "PREFLIGHT", "source file path set is invalid")
        prior = rel
        total += _exact_int(row["bytes"], minimum=1, maximum=5_000_000, label="source_file.bytes")
        if SHA256_RE.fullmatch(_exact_string(row["sha256"], label="source_file.sha256", maximum=64)) is None:
            _fault("SOURCE_FILE_HASH_REFUSED", "PREFLIGHT", "source file SHA-256 is invalid")
    if total != manifest["total_bytes"] or total != SOURCE_BYTE_TOTAL:
        _fault("SOURCE_TOTAL_REFUSED", "PREFLIGHT", "source byte total differs")
    files_digest = _sha256(_canonical_json_bytes(files, final_lf=False))
    if files_digest != manifest["files_sha256"] or files_digest != SOURCE_FILES_SHA256:
        _fault("SOURCE_AGGREGATE_REFUSED", "PREFLIGHT", "source file aggregate differs")
    paths = [str(item["path"]) for item in files if isinstance(item, dict)]
    if paths[:2] != ["README.md", "pyproject.toml"] or sum(
        path.startswith("src/mrie/") for path in paths
    ) != SOURCE_FILE_COUNT - 2:
        _fault("SOURCE_COVERAGE_REFUSED", "PREFLIGHT", "source package coverage differs")
    return manifest, payload


def _materialize_source(manifest: Mapping[str, object], destination: Path) -> dict[str, object]:
    if destination.exists():
        _fault("SOURCE_DESTINATION_COLLISION", "BOOTSTRAP", "source destination exists")
    destination.mkdir(parents=True)
    files = manifest["files"]
    assert isinstance(files, list)
    observed: list[dict[str, object]] = []
    for raw in files:
        assert isinstance(raw, dict)
        source = _rooted(raw["path"], label="source_file.path")
        payload = _read_exact_file(
            source,
            maximum=5_000_000,
            label=f"source:{raw['path']}",
            expected_bytes=int(raw["bytes"]),
            expected_sha256=str(raw["sha256"]),
        )
        target = destination.joinpath(*PurePosixPath(str(raw["path"])).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        _write_new(target, payload, label=f"materialized:{raw['path']}")
        observed.append({"path": raw["path"], "bytes": len(payload), "sha256": _sha256(payload)})
    if observed != files:
        _fault("SOURCE_MATERIALIZATION_DRIFT", "BOOTSTRAP", "materialized source differs")
    return {
        "file_count": len(observed),
        "total_bytes": sum(int(x["bytes"]) for x in observed),
        "files_sha256": _sha256(
            _canonical_json_bytes(observed, final_lf=False)
        ),
    }


def _verify_installed_source(
    manifest: Mapping[str, object],
    site_packages: Path,
) -> dict[str, object]:
    package_root = site_packages / "mrie"
    import_suffixes = set(importlib.machinery.EXTENSION_SUFFIXES)
    import_suffixes.update(importlib.machinery.SOURCE_SUFFIXES)
    import_suffixes.update(importlib.machinery.BYTECODE_SUFFIXES)
    for suffix in sorted(import_suffixes):
        if os.path.lexists(site_packages / f"mrie{suffix}"):
            _fault(
                "INSTALLED_TOP_LEVEL_IMPORT_COLLISION_REFUSED",
                "BOOTSTRAP",
                "installed site-packages contains a top-level mrie import collision",
                consumed=True,
            )
    _inspect_in_root_chain(package_root, label="installed_package")
    rows = manifest["files"]
    assert isinstance(rows, list)
    expected = [row for row in rows if isinstance(row, dict) and str(row["path"]).startswith("src/mrie/")]
    observed: list[dict[str, object]] = []
    for row in expected:
        relative = PurePosixPath(str(row["path"]))
        target = site_packages.joinpath(*relative.parts[1:])
        payload = _read_exact_file(
            target,
            maximum=5_000_000,
            label=f"installed:{row['path']}",
            expected_bytes=int(row["bytes"]),
            expected_sha256=str(row["sha256"]),
        )
        observed.append(
            {"path": row["path"], "bytes": len(payload), "sha256": _sha256(payload)}
        )
    discovered: list[str] = []
    for path in package_root.rglob("*"):
        try:
            details = os.lstat(path)
        except OSError as exc:
            raise ReproductionFault(
                "INSTALLED_SOURCE_INVENTORY_REFUSED",
                "BOOTSTRAP",
                "installed package inventory failed",
                authority_consumed=True,
            ) from exc
        if _is_reparse(details):
            _fault(
                "INSTALLED_SOURCE_REPARSE_REFUSED",
                "BOOTSTRAP",
                "installed package contains a reparse point",
                consumed=True,
            )
        if stat.S_ISDIR(details.st_mode):
            continue
        if not stat.S_ISREG(details.st_mode) or path.suffix.casefold() != ".py":
            _fault(
                "INSTALLED_SOURCE_EXTRA_ARTIFACT_REFUSED",
                "BOOTSTRAP",
                "installed package contains an unexpected non-source artifact",
                consumed=True,
            )
        discovered.append("src/" + path.relative_to(site_packages).as_posix())
    discovered.sort()
    expected_paths = [str(row["path"]) for row in expected]
    if discovered != expected_paths or observed != expected:
        _fault("INSTALLED_SOURCE_COVERAGE_REFUSED", "BOOTSTRAP", "installed source differs")
    return {
        "file_count": len(observed),
        "total_bytes": sum(int(row["bytes"]) for row in observed),
        "files_sha256": _sha256(_canonical_json_bytes(observed, final_lf=False)),
    }


def _verify_loaded_project_modules(
    manifest: Mapping[str, object],
    site_packages: Path,
) -> None:
    rows = manifest["files"]
    assert isinstance(rows, list)
    expected: dict[Path, Mapping[str, object]] = {}
    for row in rows:
        if not isinstance(row, dict) or not str(row["path"]).startswith("src/mrie/"):
            continue
        relative = PurePosixPath(str(row["path"]))
        expected[Path(os.path.abspath(site_packages.joinpath(*relative.parts[1:])))] = row
    observed = 0
    for name, module in tuple(sys.modules.items()):
        if name != "mrie" and not name.startswith("mrie."):
            continue
        origin = getattr(module, "__file__", None)
        spec = getattr(module, "__spec__", None)
        if not isinstance(origin, str) or spec is None or spec.origin != origin:
            _fault(
                "LOADED_PROJECT_MODULE_ORIGIN_REFUSED",
                "WORKER_GATE",
                "loaded project module has no exact source origin",
                consumed=True,
            )
        path = Path(os.path.abspath(origin))
        row = expected.get(path)
        if row is None:
            _fault(
                "LOADED_PROJECT_MODULE_PATH_REFUSED",
                "WORKER_GATE",
                "loaded project module escaped the verified source inventory",
                consumed=True,
            )
        _read_exact_file(
            path,
            maximum=5_000_000,
            label=f"loaded_module:{name}",
            expected_bytes=int(row["bytes"]),
            expected_sha256=str(row["sha256"]),
        )
        observed += 1
    if observed == 0:
        _fault(
            "LOADED_PROJECT_MODULE_SET_REFUSED",
            "WORKER_GATE",
            "no verified project module was loaded",
            consumed=True,
        )


def _sanitized_environment(*, allow_network: bool, ambient_root: Path) -> dict[str, str]:
    keep = ("SYSTEMROOT", "WINDIR", "COMSPEC", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE")
    env = {key: os.environ[key] for key in keep if key in os.environ}
    temp_root = ambient_root / "temp"
    home_root = ambient_root / "home"
    appdata_root = ambient_root / "appdata"
    local_appdata_root = ambient_root / "local-appdata"
    for directory in (temp_root, home_root, appdata_root, local_appdata_root):
        directory.mkdir(parents=True, exist_ok=True)
        _inspect_in_root_chain(directory, label="sanitized_environment")
    env.update(
        {
            "PYTHONUTF8": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
            "PYTHONHASHSEED": "0",
            "PIP_DISABLE_PIP_VERSION_CHECK": "1",
            "PIP_NO_INPUT": "1",
            "PIP_RETRIES": "0",
            "PIP_RESUME_RETRIES": "0",
            "PIP_CONFIG_FILE": os.devnull,
            "PIP_CACHE_DIR": str(ambient_root / "pip-cache-disabled"),
            "TEMP": str(temp_root),
            "TMP": str(temp_root),
            "TMPDIR": str(temp_root),
            "HOME": str(home_root),
            "USERPROFILE": str(home_root),
            "APPDATA": str(appdata_root),
            "LOCALAPPDATA": str(local_appdata_root),
        }
    )
    if allow_network:
        env.update(
            {
                "HTTP_PROXY": "",
                "HTTPS_PROXY": "",
                "ALL_PROXY": "",
                "NO_PROXY": "",
            }
        )
    else:
        env.update(
            {
                "HTTP_PROXY": "http://127.0.0.1:9",
                "HTTPS_PROXY": "http://127.0.0.1:9",
                "ALL_PROXY": "http://127.0.0.1:9",
                "NO_PROXY": "",
            }
        )
    return env


def _run_command(
    argv: Sequence[str],
    *,
    label: str,
    cwd: Path,
    deadline: float,
    capture_limit: int,
    allow_network: bool,
    ambient_root: Path,
    capture_root: Path,
) -> CommandResult:
    if re.fullmatch(r"[a-z0-9-]{1,48}", label) is None:
        _fault("COMMAND_LABEL_REFUSED", "PROCESS", "command label is invalid")
    started = time.monotonic()
    remaining = deadline - started
    if remaining <= 0:
        _fault("DEADLINE_EXPIRED", "PROCESS", "command deadline expired")
    capture_root.mkdir(parents=True, exist_ok=True)
    _inspect_in_root_chain(capture_root, label="capture_root")
    stdout_path = capture_root / f"{label}.stdout.bin"
    stderr_path = capture_root / f"{label}.stderr.bin"
    termination = "EXITED"
    process: subprocess.Popen[bytes] | None = None
    stream_states: dict[str, dict[str, object]] = {
        "stdout": {"bytes": 0, "eof": False, "overflow": False, "error": False},
        "stderr": {"bytes": 0, "eof": False, "overflow": False, "error": False},
    }

    def stop_process() -> None:
        nonlocal termination
        if process is None or process.poll() is not None:
            return
        try:
            process.terminate()
        except OSError:
            termination = f"{termination}__TERMINATE_FAILED"
        try:
            process.wait(timeout=5)
            return
        except (OSError, subprocess.TimeoutExpired):
            termination = f"{termination}__KILL_REQUIRED"
        try:
            process.kill()
            process.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            termination = f"{termination}__TERMINATION_UNPROVED"

    def drain_stream(
        stream: BinaryIO,
        handle: BinaryIO,
        state: dict[str, object],
    ) -> None:
        while state["eof"] is False and state["overflow"] is False:
            try:
                chunk = os.read(stream.fileno(), 65_536)
            except BlockingIOError:
                return
            except OSError:
                state["error"] = True
                return
            if not chunk:
                state["eof"] = True
                return
            retained = int(state["bytes"])
            remaining = capture_limit - retained
            if remaining > 0:
                bounded = chunk[:remaining]
                handle.write(bounded)
                state["bytes"] = retained + len(bounded)
            if len(chunk) > remaining:
                state["overflow"] = True
                return

    try:
        with stdout_path.open("xb") as stdout_handle, stderr_path.open("xb") as stderr_handle:
            process = subprocess.Popen(
                list(argv),
                cwd=cwd,
                env=_sanitized_environment(
                    allow_network=allow_network,
                    ambient_root=ambient_root,
                ),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=False,
                close_fds=True,
            )
            try:
                if process.stdout is None or process.stderr is None:
                    _fault(
                        "CAPTURE_PIPE_REFUSED",
                        "PROCESS",
                        "child capture pipes are unavailable",
                        consumed=True,
                    )
                os.set_blocking(process.stdout.fileno(), False)
                os.set_blocking(process.stderr.fileno(), False)
                drain_deadline: float | None = None
                while True:
                    drain_stream(process.stdout, stdout_handle, stream_states["stdout"])
                    drain_stream(process.stderr, stderr_handle, stream_states["stderr"])
                    if any(bool(state["error"]) for state in stream_states.values()):
                        termination = "CAPTURE_READ_ERROR"
                        stop_process()
                        break
                    if any(bool(state["overflow"]) for state in stream_states.values()):
                        termination = "CAPTURE_LIMIT_EXCEEDED"
                        stop_process()
                        break
                    now = time.monotonic()
                    if process.poll() is None and now >= deadline:
                        termination = "DEADLINE_EXPIRED"
                        stop_process()
                        break
                    if process.poll() is not None:
                        if all(bool(state["eof"]) for state in stream_states.values()):
                            break
                        if drain_deadline is None:
                            drain_deadline = min(deadline, now + 5.0)
                        if now >= drain_deadline:
                            termination = "CAPTURE_NOT_QUIESCENT"
                            break
                    time.sleep(0.01)
                if process.stdout is not None:
                    process.stdout.close()
                if process.stderr is not None:
                    process.stderr.close()
                stdout_handle.flush()
                stderr_handle.flush()
                os.fsync(stdout_handle.fileno())
                os.fsync(stderr_handle.fileno())
            except BaseException:
                if termination == "EXITED":
                    termination = "CONTROLLER_EXCEPTION"
                stop_process()
                if process.stdout is not None:
                    process.stdout.close()
                if process.stderr is not None:
                    process.stderr.close()
                raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise ReproductionFault("PROCESS_LAUNCH_OR_WAIT_REFUSED", "PROCESS", "command failed") from exc
    if process is None or process.returncode is None:
        _fault("PROCESS_RETURN_CODE_REFUSED", "PROCESS", "command return code is unavailable")
    def capture_identity(path: Path, stream: str) -> tuple[int, str]:
        _require_regular(
            path,
            maximum=capture_limit,
            label=f"{label}.{stream}",
            minimum=0,
        )
        payload = _read_exact_file(
            path,
            maximum=capture_limit,
            label=f"{label}.{stream}",
            minimum=0,
        )
        return len(payload), _sha256(payload)

    stdout_bytes, stdout_sha256 = capture_identity(stdout_path, "stdout")
    stderr_bytes, stderr_sha256 = capture_identity(stderr_path, "stderr")
    return CommandResult(
        label,
        tuple(argv),
        process.returncode,
        termination,
        stdout_path.relative_to(AUTHORIZED_ROOT).as_posix(),
        stdout_sha256,
        stderr_path.relative_to(AUTHORIZED_ROOT).as_posix(),
        stderr_sha256,
        stdout_bytes,
        stderr_bytes,
        True,
        time.monotonic() - started,
    )


def _require_success(result: CommandResult, *, label: str) -> None:
    if result.termination != "EXITED" or result.returncode != 0:
        _fault(
            "COMMAND_FAILED",
            "BOOTSTRAP",
            f"{label} ended {result.termination} with code {result.returncode}",
            consumed=True,
        )


def _single_wheel(directory: Path) -> Path:
    try:
        entries = list(os.scandir(directory))
    except OSError as exc:
        raise ReproductionFault("WHEEL_INVENTORY_REFUSED", "BOOTSTRAP", "wheel inventory failed") from exc
    files = [Path(item.path) for item in entries if item.is_file(follow_symlinks=False)]
    if len(entries) != 1 or len(files) != 1 or files[0].suffix.casefold() != ".whl":
        _fault("WHEEL_INVENTORY_REFUSED", "BOOTSTRAP", "wheel output is not exactly one file")
    return files[0]


def _assurance_disclosures() -> dict[str, object]:
    return {
        "assurance": "USER_ACCEPTED_REDUCED_ASSURANCE_ONE_RUN",
        "filesystem_containment": False,
        "network_egress_protection": False,
        "network_hosts": "APPLICATION_DECLARED_ONLY",
        "redirect_enforcement": False,
        "process_tree_containment": False,
        "process_tree_quiescence": "NOT_INDEPENDENTLY_PROVED",
        "same_account_concurrent_mutation_protection": False,
        "authority_consumption": "CREATE_ONCE_RECORD_BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT",
        "controller_startup_pre_entry_execution": "DISCLOSED_UNATTESTED_BASE_RUNTIME_CLOSURE",
        "base_runtime_identity": "EXECUTABLE_BYTES_ONLY",
        "base_runtime_startup_import_closure": "UNATTESTED",
        "scratch_runtime_startup_import_closure": "UNATTESTED",
        "worker_pre_gate_site_processing": False,
        "worker_network_api_denial": "SOCKET_CONNECT_DNS_AND_CREATE_CONNECTION_PATCHED",
        "worker_child_process_api_denial": "SUBPROCESS_PUBLIC_CREATION_APIS_PATCHED",
        "dependency_command_site_processing": "HASH_LOCKED_BUT_NOT_INDEPENDENTLY_ATTESTED",
        "private_worker_parent_authentication": "BEST_EFFORT_BINDING_NOT_A_SECURITY_BOUNDARY",
        "accepted_comparison_identity": "EXACT_SILVER_QUALITY_RUN_MANIFEST_PARTITION_SCHEMA_AND_STABLE_ROWS",
        "capture_enforcement": "BOUNDED_NONBLOCKING_PIPE_PREFIX_WITH_EOF_OR_NONPASS",
        "child_observation": "RETURNCODE_AND_CAPTURE_HANDLE_CLOSE_RECORDED",
        "terminal_publication": "CREATE_ONCE_PENDING_THEN_WINDOWS_NO_REPLACE_RENAME_AND_EXACT_READBACK",
        "automatic_retry": False,
    }


def _terminal_value(
    plan: Mapping[str, object],
    *,
    status: str,
    stage: str,
    reason_code: str | None,
    consumed: bool,
    worker_returncode: int | None,
    worker_result: dict[str, object] | None,
    commands: Sequence[dict[str, object]],
) -> dict[str, object]:
    value = {
        "schema": "mrie.phase3d.silver_reproduction_successor.terminal.v2",
        "action_id": plan["action_id"],
        "mode": PUBLIC_MODE,
        "reproduction_id": plan["reproduction_id"],
        "status": status,
        "stage": stage,
        "reason_code": reason_code,
        "authority_disposition": "CONSUMED" if consumed else "NOT_CONSUMED",
        "worker_returncode": worker_returncode,
        "worker_result": worker_result,
        "controller_commands": list(commands),
        "output_disposition": (
            "RETAINED_CANDIDATE"
            if status == "PASS_CANDIDATE_PENDING_ROOT_READBACK"
            else "RETAINED_IF_MATERIALIZED"
        ) if consumed else "NOT_AUTHORIZED",
        "failure_material_disposition": (
            "PENDING_ROOT_READBACK"
            if status == "PASS_CANDIDATE_PENDING_ROOT_READBACK"
            else "IMMUTABLE_REVIEW_REQUIRED"
        ),
        "cleanup_disposition": "NO_AUTOMATIC_DELETION",
        "retry_disposition": "NO_AUTOMATIC_RETRY",
        "assurance_disclosures": _assurance_disclosures(),
        "completed_at_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }
    return _closed_object(value, TERMINAL_KEYS, label="controller_terminal")


def _pass_sha256(value: object, *, label: str) -> str:
    digest = _exact_string(value, label=label, maximum=64)
    if SHA256_RE.fullmatch(digest) is None:
        _fault("WORKER_RESULT_HASH_REFUSED", "WORKER", f"{label} is not an exact SHA-256", consumed=True)
    return digest


def _validate_silver_verification(
    value: object,
    *,
    label: str,
    expected_count: int,
    expected_snapshot_id: str | None = None,
) -> dict[str, object]:
    report = _closed_object(value, SILVER_VERIFICATION_KEYS, label=label)
    snapshot_id = _exact_string(report["snapshot_id"], label=f"{label}.snapshot_id", maximum=128)
    partition_count = _exact_int(
        report["partition_count"],
        minimum=0,
        maximum=1_000_000,
        label=f"{label}.partition_count",
    )
    record_count = _exact_int(
        report["record_count"],
        minimum=0,
        maximum=100_000_000,
        label=f"{label}.record_count",
    )
    if (
        report["status"] != "PASS"
        or partition_count != 1
        or record_count != expected_count
        or report["findings"] != []
        or (expected_snapshot_id is not None and snapshot_id != expected_snapshot_id)
    ):
        _fault("WORKER_VERIFICATION_REFUSED", "WORKER", f"{label} is not an exact pass", consumed=True)
    return report


def _validate_stable_equivalence(
    value: object,
    *,
    label: str,
    expected_count: int,
) -> dict[str, object]:
    report = _closed_object(value, STABLE_EQUIVALENCE_KEYS, label=label)
    required_true = (
        "schema_equal",
        "stable_rows_equal",
        "stable_manifest_equal",
        "quality_decisions_equal",
        "run_decisions_equal",
        "coverage_equal",
        "parent_raw_identity_equal",
    )
    if (
        report["result"] != "STABLE_EQUIVALENCE_CONFIRMED"
        or any(report[key] is not True for key in required_true)
        or type(report["physical_partition_hashes_equal"]) is not bool
        or report["record_count"] != expected_count
        or report["row_volatile_fields"] != list(ROW_VOLATILE_FIELDS)
        or report["manifest_volatile_fields"] != list(MANIFEST_VOLATILE_FIELDS)
        or report["partition_volatile_fields"] != list(PARTITION_VOLATILE_FIELDS)
        or report["quality_volatile_fields"] != list(QUALITY_VOLATILE_FIELDS)
        or report["run_volatile_fields"] != list(RUN_VOLATILE_FIELDS)
    ):
        _fault("WORKER_EQUIVALENCE_REFUSED", "WORKER", f"{label} is not an exact pass", consumed=True)
    hash_keys = (
        "accepted_stable_row_sha256",
        "reproduced_stable_row_sha256",
        "accepted_stable_manifest_sha256",
        "reproduced_stable_manifest_sha256",
        "accepted_stable_quality_sha256",
        "reproduced_stable_quality_sha256",
        "accepted_stable_run_sha256",
        "reproduced_stable_run_sha256",
        "accepted_manifest_sha256",
        "reproduced_manifest_sha256",
        "accepted_quality_manifest_sha256",
        "reproduced_quality_manifest_sha256",
        "accepted_run_manifest_sha256",
        "reproduced_run_manifest_sha256",
        "accepted_partition_sha256",
        "reproduced_partition_sha256",
    )
    for key in hash_keys:
        _pass_sha256(report[key], label=f"{label}.{key}")
    equal_pairs = (
        ("accepted_stable_row_sha256", "reproduced_stable_row_sha256"),
        ("accepted_stable_manifest_sha256", "reproduced_stable_manifest_sha256"),
        ("accepted_stable_quality_sha256", "reproduced_stable_quality_sha256"),
        ("accepted_stable_run_sha256", "reproduced_stable_run_sha256"),
    )
    if any(report[left] != report[right] for left, right in equal_pairs):
        _fault("WORKER_STABLE_HASH_REFUSED", "WORKER", f"{label} stable hashes differ", consumed=True)
    _exact_int(
        report["accepted_partition_bytes"],
        minimum=1,
        maximum=100_000_000,
        label=f"{label}.accepted_partition_bytes",
    )
    _exact_int(
        report["reproduced_partition_bytes"],
        minimum=1,
        maximum=100_000_000,
        label=f"{label}.reproduced_partition_bytes",
    )
    physical_equal = report["accepted_partition_sha256"] == report["reproduced_partition_sha256"]
    if report["physical_partition_hashes_equal"] is not physical_equal:
        _fault("WORKER_PHYSICAL_HASH_REFUSED", "WORKER", f"{label} physical-hash claim differs", consumed=True)
    return report


def _validate_reference_identity(value: object, *, label: str) -> dict[str, object]:
    reference = _closed_object(value, REFERENCE_KEYS, label=label)
    raw = _closed_object(reference["raw"], RAW_REFERENCE_KEYS, label=f"{label}.raw")
    silver = _closed_object(reference["silver"], SILVER_REFERENCE_KEYS, label=f"{label}.silver")
    if raw != {
        "file_count": RAW_FILE_COUNT,
        "byte_total": RAW_BYTE_TOTAL,
        "aggregate_sha256": RAW_AGGREGATE_SHA256,
    }:
        _fault("WORKER_RAW_REFERENCE_REFUSED", "WORKER", f"{label} raw identity differs", consumed=True)
    if (
        silver["manifest_sha256"] != ACCEPTED_SILVER_MANIFEST_SHA256
        or silver["partition_bytes"] != ACCEPTED_SILVER_PARTITION_BYTES
        or silver["partition_sha256"] != ACCEPTED_SILVER_PARTITION_SHA256
        or silver["record_count"] != ACCEPTED_RECORD_COUNT
    ):
        _fault("WORKER_SILVER_REFERENCE_REFUSED", "WORKER", f"{label} silver identity differs", consumed=True)
    for key in (
        "manifest_sha256",
        "quality_manifest_sha256",
        "run_manifest_sha256",
        "partition_sha256",
        "schema_sha256",
    ):
        _pass_sha256(silver[key], label=f"{label}.silver.{key}")
    return reference


def _validate_live_reference_binding(
    before: Mapping[str, object],
    after: Mapping[str, object],
    live_equivalence: Mapping[str, object],
) -> None:
    if before != after:
        _fault("WORKER_REFERENCE_DRIFT_REFUSED", "WORKER", "accepted references changed", consumed=True)
    before_silver = before["silver"]
    assert isinstance(before_silver, Mapping)
    if (
        live_equivalence["accepted_quality_manifest_sha256"]
        != before_silver["quality_manifest_sha256"]
        or live_equivalence["accepted_run_manifest_sha256"]
        != before_silver["run_manifest_sha256"]
    ):
        _fault(
            "WORKER_LIVE_CROSS_BINDING_REFUSED",
            "WORKER",
            "live quality or run identity does not reconcile with the before reference",
            consumed=True,
        )


def _validate_worker_pass_result(
    worker_result: Mapping[str, object],
    plan: Mapping[str, object],
) -> None:
    started = _parse_utc(worker_result["started_at_utc"], label="worker_result.started_at_utc")
    completed = _parse_utc(worker_result["completed_at_utc"], label="worker_result.completed_at_utc")
    accepted = _parse_utc(plan["accepted_at_utc"], label="accepted_at_utc")
    expires = _parse_utc(plan["expires_at_utc"], label="expires_at_utc")
    if (
        worker_result["stage"] != "COMPLETE"
        or worker_result["reason_code"] is not None
        or not accepted <= started <= completed <= expires
        or completed > datetime.now(UTC)
    ):
        _fault("WORKER_COMPLETION_REFUSED", "WORKER", "worker completion binding differs", consumed=True)

    rehearsal = _closed_object(worker_result["rehearsal"], REHEARSAL_RESULT_KEYS, label="rehearsal")
    if rehearsal["status"] != "PASS" or rehearsal["record_count"] != REHEARSAL_RECORD_COUNT:
        _fault("WORKER_REHEARSAL_REFUSED", "WORKER", "rehearsal result differs", consumed=True)
    accepted_verification = _validate_silver_verification(
        rehearsal["accepted_verification"],
        label="rehearsal.accepted_verification",
        expected_count=REHEARSAL_RECORD_COUNT,
    )
    reproduced_verification = _validate_silver_verification(
        rehearsal["reproduced_verification"],
        label="rehearsal.reproduced_verification",
        expected_count=REHEARSAL_RECORD_COUNT,
    )
    if accepted_verification["snapshot_id"] != reproduced_verification["snapshot_id"]:
        _fault("WORKER_REHEARSAL_SNAPSHOT_REFUSED", "WORKER", "rehearsal snapshots differ", consumed=True)
    _validate_stable_equivalence(
        rehearsal["stable_equivalence"],
        label="rehearsal.stable_equivalence",
        expected_count=REHEARSAL_RECORD_COUNT,
    )

    live = _closed_object(worker_result["live_reproduction"], LIVE_RESULT_KEYS, label="live_reproduction")
    expected_directory = f"{plan['output_root']}/{ACCEPTED_SILVER_SNAPSHOT_ID}"
    if (
        live["status"] != "PASS"
        or live["output_directory"] != expected_directory
        or live["snapshot_id"] != ACCEPTED_SILVER_SNAPSHOT_ID
        or live["record_count"] != ACCEPTED_RECORD_COUNT
        or live["quality_state"] != "WARN"
    ):
        _fault("WORKER_LIVE_RESULT_REFUSED", "WORKER", "live result differs", consumed=True)
    live_manifest = _pass_sha256(live["manifest_sha256"], label="live_reproduction.manifest_sha256")
    live_partition = _pass_sha256(live["partition_sha256"], label="live_reproduction.partition_sha256")
    _validate_silver_verification(
        live["verification"],
        label="live_reproduction.verification",
        expected_count=ACCEPTED_RECORD_COUNT,
        expected_snapshot_id=ACCEPTED_SILVER_SNAPSHOT_ID,
    )
    live_equivalence = _validate_stable_equivalence(
        live["stable_equivalence"],
        label="live_reproduction.stable_equivalence",
        expected_count=ACCEPTED_RECORD_COUNT,
    )
    if (
        live_equivalence["accepted_manifest_sha256"] != ACCEPTED_SILVER_MANIFEST_SHA256
        or live_equivalence["accepted_partition_sha256"] != ACCEPTED_SILVER_PARTITION_SHA256
        or live_equivalence["accepted_partition_bytes"] != ACCEPTED_SILVER_PARTITION_BYTES
        or live_equivalence["reproduced_manifest_sha256"] != live_manifest
        or live_equivalence["reproduced_partition_sha256"] != live_partition
    ):
        _fault("WORKER_LIVE_CROSS_BINDING_REFUSED", "WORKER", "live identities do not reconcile", consumed=True)

    before = _validate_reference_identity(worker_result["reference_before"], label="reference_before")
    after = _validate_reference_identity(worker_result["reference_after"], label="reference_after")
    _validate_live_reference_binding(before, after, live_equivalence)


def _controller_inner(action_id: str, plan_sha256: str) -> int:
    if ACTION_ID_RE.fullmatch(action_id) is None:
        _fault("ACTION_ID_REFUSED", "ARGUMENTS", "action identifier is invalid")
    plan_path = _rooted(
        f"reports/phase3d-reproduction-authorities/{action_id}.plan.json",
        label="authority_plan_path",
    )
    plan_value, plan_payload = _load_json(
        plan_path,
        maximum=MAX_PLAN_BYTES,
        label="authority_plan",
        expected_sha256=plan_sha256,
    )
    plan = _validate_plan(plan_value, expected_mode=PUBLIC_MODE)
    if plan["action_id"] != action_id:
        _fault("ACTION_BINDING_REFUSED", "PLAN", "action identifier differs")
    launch_consumption = _verify_launch_consumption(plan)
    scratch = _rooted(plan["scratch_root"], label="scratch_root")
    terminal = _rooted(plan["terminal_path"], label="terminal_path")
    command_results: list[dict[str, object]] = []
    worker_returncode: int | None = None
    worker_result_identity: dict[str, object] | None = None
    authority_consumed = True
    try:
        if os.path.lexists(scratch):
            _fault("PREEXISTING_ACTION_PATH_REFUSED", "PREFLIGHT", "action root already exists")
        scratch.mkdir(parents=True)
        _inspect_in_root_chain(scratch, label="scratch_root")
        evidence = scratch / "evidence"
        captures = evidence / "captures"
        ambient = scratch / "ambient"
        wheels = scratch / "wheels"
        source_root = scratch / "source"
        for directory in (evidence, captures, ambient, wheels):
            directory.mkdir(parents=True, exist_ok=False)
            _inspect_in_root_chain(directory, label="action_directory")
        deadline = time.monotonic() + int(plan["deadline_seconds"])
        capture_limit = int(plan["capture_limit_bytes"])
        static_inputs = _verify_static_identities(plan)
        source_manifest, _ = _load_source_manifest(plan)
        source_inventory = _materialize_source(source_manifest, source_root)
        consumption_identity = launch_consumption
        rehearsal_output = _rooted(
            plan["rehearsal_output_root"],
            label="rehearsal_output_root",
        )
        if os.path.lexists(rehearsal_output):
            _fault(
                "PREEXISTING_REHEARSAL_OUTPUT_REFUSED",
                "PREFLIGHT",
                "one-shot rehearsal output exists",
                consumed=True,
            )
        runtime_identity = _verify_runtime_identity(plan)
        runtime_root = scratch / "runtime"
        base_python = str(Path(str(plan["runtime"]["base_python_path"])))

        def run(label: str, argv: Sequence[str], *, network: bool = False) -> CommandResult:
            result = _run_command(
                argv,
                label=label,
                cwd=scratch,
                deadline=deadline,
                capture_limit=capture_limit,
                allow_network=network,
                ambient_root=ambient,
                capture_root=captures,
            )
            command_results.append(asdict(result))
            return result

        venv_result = run("venv", [base_python, "-I", "-m", "venv", str(runtime_root)])
        _require_success(venv_result, label="venv")
        runtime_python = runtime_root / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        _require_regular(runtime_python, maximum=100_000_000, label="scratch_runtime")
        install_result = run(
            "locked-install",
            [
                str(runtime_python),
                "-I",
                "-m",
                "pip",
                "install",
                "--no-cache-dir",
                "--disable-pip-version-check",
                "--no-input",
                "--retries",
                "0",
                "--resume-retries",
                "0",
                "--require-hashes",
                "--only-binary=:all:",
                "--index-url",
                ALLOWED_INDEX_URL,
                "-r",
                str(AUTHORIZED_ROOT / LOCK_RELATIVE),
            ],
            network=True,
        )
        _require_success(install_result, label="locked dependency install")
        build_result = run(
            "wheel-build",
            [
                str(runtime_python),
                "-I",
                "-m",
                "build",
                "--wheel",
                "--no-isolation",
                "--outdir",
                str(wheels),
                str(source_root),
            ],
        )
        _require_success(build_result, label="wheel build")
        wheel = _single_wheel(wheels)
        wheel_payload = _read_exact_file(wheel, maximum=20_000_000, label="project_wheel")
        wheel_identity = {
            "path": wheel.relative_to(AUTHORIZED_ROOT).as_posix(),
            "bytes": len(wheel_payload),
            "sha256": _sha256(wheel_payload),
        }
        project_install = run(
            "project-install",
            [
                str(runtime_python),
                "-I",
                "-m",
                "pip",
                "install",
                "--no-cache-dir",
                "--disable-pip-version-check",
                "--no-input",
                "--no-deps",
                "--no-compile",
                str(wheel),
            ],
        )
        _require_success(project_install, label="project wheel install")
        pip_check = run("pip-check", [str(runtime_python), "-I", "-m", "pip", "check"])
        _require_success(pip_check, label="pip check")
        site_packages = runtime_root / ("Lib/site-packages" if os.name == "nt" else "lib")
        if os.name != "nt":
            _fault("NON_WINDOWS_RUNTIME_REFUSED", "BOOTSTRAP", "successor is Windows-bound", consumed=True)
        installed_source = _verify_installed_source(source_manifest, site_packages)
        runtime_python_payload = _read_exact_file(
            runtime_python,
            maximum=100_000_000,
            label="scratch_runtime_final",
        )
        nonce = secrets.token_hex(32)
        lease = {
            "schema": "mrie.phase3d.silver_reproduction_successor.controller_lease.v1",
            "action_id": action_id,
            "controller_pid": os.getpid(),
            "nonce_sha256": _sha256(nonce.encode("ascii")),
        }
        lease_identity = _write_new(
            evidence / "controller-lease.json",
            _canonical_json_bytes(lease),
            label="controller_lease",
        )
        worker_result_path = evidence / "worker-result.json"
        worker_plan = {
            "schema": "mrie.phase3d.silver_reproduction_successor.worker_plan.v2",
            "action_id": action_id,
            "controller_pid": os.getpid(),
            "controller_nonce": nonce,
            "authority_plan_path": plan_path.relative_to(AUTHORIZED_ROOT).as_posix(),
            "authority_plan_sha256": _sha256(plan_payload),
            "authority_consumption": consumption_identity,
            "lease": lease_identity,
            "static_inputs": {**static_inputs, "base_runtime": runtime_identity},
            "runtime_python": runtime_python.relative_to(AUTHORIZED_ROOT).as_posix(),
            "runtime_python_bytes": len(runtime_python_payload),
            "runtime_python_sha256": _sha256(runtime_python_payload),
            "source_inventory": source_inventory,
            "installed_source": installed_source,
            "wheel": wheel_identity,
            "controller_commands": list(command_results),
            "worker_result_path": worker_result_path.relative_to(AUTHORIZED_ROOT).as_posix(),
            "deadline_epoch_seconds": int(time.time() + max(1, deadline - time.monotonic())),
        }
        worker_plan_identity = _write_new(
            evidence / "worker-plan.json",
            _canonical_json_bytes(worker_plan),
            label="worker_plan",
        )
        worker = run(
            "worker",
            [
                str(runtime_python),
                "-I",
                "-S",
                str(AUTHORIZED_ROOT / ENTRY_RELATIVE),
                "--worker-action-id",
                action_id,
                "--worker-plan-sha256",
                str(worker_plan_identity["sha256"]),
            ],
        )
        worker_returncode = worker.returncode
        worker_value, worker_payload = _load_json(
            worker_result_path,
            maximum=4_000_000,
            label="worker_result",
        )
        worker_result = _closed_object(worker_value, WORKER_RESULT_KEYS, label="worker_result")
        worker_result_identity = {
            "path": worker_result_path.relative_to(AUTHORIZED_ROOT).as_posix(),
            "bytes": len(worker_payload),
            "sha256": _sha256(worker_payload),
        }
        if (
            worker.returncode != 0
            or worker.termination != "EXITED"
            or worker_result["schema"]
            != "mrie.phase3d.silver_reproduction_successor.worker_result.v2"
            or worker_result["status"] != "PASS_CANDIDATE"
            or worker_result["action_id"] != action_id
            or worker_result["mode"] != PUBLIC_MODE
            or worker_result["reproduction_id"] != plan["reproduction_id"]
            or worker_result["authority_disposition"] != "CONSUMED"
            or worker_result["hard_exclusions"] != HARD_EXCLUSIONS
            or worker_result["failure_material_disposition"] != "NOT_APPLICABLE"
            or worker_result["retry_disposition"] != "NO_AUTOMATIC_RETRY"
        ):
            _fault("WORKER_REFUSED", "WORKER", "worker did not return a bound pass candidate", consumed=True)
        _validate_worker_pass_result(worker_result, plan)
        terminal_value = _terminal_value(
            plan,
            status="PASS_CANDIDATE_PENDING_ROOT_READBACK",
            stage="COMPLETE",
            reason_code=None,
            consumed=True,
            worker_returncode=worker_returncode,
            worker_result=worker_result_identity,
            commands=command_results,
        )
        _publish_terminal(terminal, _canonical_json_bytes(terminal_value), label="controller_terminal")
        return 0
    except Exception as raw_exc:
        exc = (
            raw_exc
            if isinstance(raw_exc, ReproductionFault)
            else ReproductionFault("UNEXPECTED_CONTROLLER_REFUSAL", "CONTROLLER", type(raw_exc).__name__)
        )
        consumed = authority_consumed or exc.authority_consumed
        refusal = _terminal_value(
            plan,
            status="REFUSED",
            stage=exc.stage,
            reason_code=exc.code,
            consumed=consumed,
            worker_returncode=worker_returncode,
            worker_result=worker_result_identity,
            commands=command_results,
        )
        try:
            if not os.path.lexists(terminal):
                _publish_terminal(terminal, _canonical_json_bytes(refusal), label="controller_terminal")
        except Exception:
            pass
        raise exc


def _controller(action_id: str, plan_sha256: str) -> int:
    terminal = _rooted(
        f"reports/phase3d-reproduction-authorities/{action_id}.terminal.json",
        label="outer_terminal_path",
    )
    try:
        return _controller_inner(action_id, plan_sha256)
    except Exception as raw_exc:
        exc = (
            raw_exc
            if isinstance(raw_exc, ReproductionFault)
            else ReproductionFault(
                "UNEXPECTED_CONTROLLER_REFUSAL",
                "CONTROLLER",
                type(raw_exc).__name__,
                authority_consumed=True,
            )
        )
        if not exc.authority_consumed:
            exc = ReproductionFault(
                exc.code,
                exc.stage,
                str(exc),
                authority_consumed=True,
            )
        refusal = _closed_object(
            {
                "schema": "mrie.phase3d.silver_reproduction_successor.terminal.v2",
                "action_id": action_id,
                "mode": PUBLIC_MODE,
                "reproduction_id": "unresolved",
                "status": "REFUSED",
                "stage": exc.stage,
                "reason_code": exc.code,
                "authority_disposition": "CONSUMED",
                "worker_returncode": None,
                "worker_result": None,
                "controller_commands": [],
                "output_disposition": "RETAINED_IF_MATERIALIZED",
                "failure_material_disposition": "IMMUTABLE_REVIEW_REQUIRED",
                "cleanup_disposition": "NO_AUTOMATIC_DELETION",
                "retry_disposition": "NO_AUTOMATIC_RETRY",
                "assurance_disclosures": _assurance_disclosures(),
                "completed_at_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            },
            TERMINAL_KEYS,
            label="outer_controller_terminal",
        )
        try:
            if not os.path.lexists(terminal):
                _publish_terminal(
                    terminal,
                    _canonical_json_bytes(refusal),
                    label="outer_controller_terminal",
                )
        except Exception:
            pass
        raise exc


class _NetworkDeniedSocket(socket.socket):
    def connect(self, _address: object) -> NoReturn:
        _fault("WORKER_NETWORK_REFUSED", "WORKER", "worker network is prohibited", consumed=True)

    def connect_ex(self, _address: object) -> int:
        _fault("WORKER_NETWORK_REFUSED", "WORKER", "worker network is prohibited", consumed=True)


def _worker_network_refused(*_args: object, **_kwargs: object) -> NoReturn:
    _fault("WORKER_NETWORK_REFUSED", "WORKER", "worker network is prohibited", consumed=True)


def _worker_process_refused(*_args: object, **_kwargs: object) -> NoReturn:
    _fault(
        "WORKER_CHILD_PROCESS_REFUSED",
        "WORKER",
        "worker child process creation is prohibited",
        consumed=True,
    )


def _stable_value(value: object) -> object:
    if isinstance(value, datetime):
        return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, bytes):
        return value.hex().upper()
    if isinstance(value, (list, tuple)):
        return [_stable_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _stable_value(item) for key, item in value.items()}
    return value


def _stable_mapping(mapping: Mapping[str, object], volatile: Sequence[str]) -> dict[str, object]:
    return {key: _stable_value(value) for key, value in mapping.items() if key not in volatile}


def _stable_row_digest(rows: Sequence[dict[str, object]]) -> str:
    encoded = [
        _canonical_json_bytes(
            {key: _stable_value(value) for key, value in row.items() if key not in ROW_VOLATILE_FIELDS},
            final_lf=False,
        )
        for row in rows
    ]
    digest = hashlib.sha256()
    for item in sorted(encoded):
        digest.update(item)
        digest.update(b"\n")
    return digest.hexdigest().upper()


def _stable_manifest(mapping: Mapping[str, object], stable_rows: str) -> dict[str, object]:
    projected = _stable_mapping(mapping, MANIFEST_VOLATILE_FIELDS)
    partitions = projected.get("partitions")
    if not isinstance(partitions, list):
        _fault("MANIFEST_SHAPE_REFUSED", "COMPARE", "silver partitions are invalid", consumed=True)
    stable_partitions: list[dict[str, object]] = []
    for item in partitions:
        if not isinstance(item, dict):
            _fault("MANIFEST_SHAPE_REFUSED", "COMPARE", "silver partition is invalid", consumed=True)
        row = {key: value for key, value in item.items() if key not in PARTITION_VOLATILE_FIELDS}
        row["stable_row_sha256"] = stable_rows
        stable_partitions.append(row)
    projected["partitions"] = stable_partitions
    return projected


def _load_silver_bundle(root: Path, directory: Path, deps: Mapping[str, object]) -> dict[str, object]:
    safe_read_bytes = deps["safe_read_bytes"]
    load_silver = deps["load_silver_snapshot_manifest"]
    read_table = deps["read_observation_table"]
    quality_type = deps["QualityManifest"]
    run_type = deps["RunManifest"]
    canonical_manifest = deps["canonical_manifest_bytes"]
    manifest_path = directory / "manifests" / "snapshot.json"
    quality_path = directory / "manifests" / "quality.json"
    run_path = directory / "manifests" / "run.json"
    manifest, manifest_hash = load_silver(manifest_path, root)
    if len(manifest.partitions) != 1:
        _fault("SILVER_PARTITION_COUNT_REFUSED", "COMPARE", "silver partition count differs", consumed=True)
    partition_path = root / Path(manifest.partitions[0].path)
    expected_partition_path = directory / "observations.parquet"
    try:
        expected_partition_relative = expected_partition_path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ReproductionFault(
            "SILVER_DIRECTORY_ROOT_REFUSED",
            "COMPARE",
            "silver snapshot directory escaped its comparison root",
            authority_consumed=True,
        ) from exc
    if (
        manifest.partitions[0].path != expected_partition_relative
        or Path(os.path.abspath(partition_path)) != Path(os.path.abspath(expected_partition_path))
    ):
        _fault(
            "SILVER_PARTITION_PATH_REFUSED",
            "COMPARE",
            "silver partition is not bound to its snapshot directory",
            consumed=True,
        )
    partition = safe_read_bytes(partition_path, root)
    table = read_table(partition)
    rows = table.to_pylist()
    quality_bytes = safe_read_bytes(quality_path, root)
    run_bytes = safe_read_bytes(run_path, root)
    quality = quality_type.model_validate_json(quality_bytes, strict=False)
    run = run_type.model_validate_json(run_bytes, strict=False)
    if canonical_manifest(quality) != quality_bytes or canonical_manifest(run) != run_bytes:
        _fault("MANIFEST_CANONICAL_BYTES_REFUSED", "COMPARE", "quality or run bytes are not canonical", consumed=True)
    if (
        quality.quality_manifest_id != manifest.quality_manifest_id
        or quality.snapshot_id != manifest.snapshot_id
        or quality.run_id != manifest.run_id
        or run.run_id != manifest.run_id
        or run.output_snapshot_id != manifest.snapshot_id
    ):
        _fault("MANIFEST_CROSS_BINDING_REFUSED", "COMPARE", "silver manifests do not reconcile", consumed=True)
    return {
        "directory": directory,
        "manifest": manifest,
        "manifest_sha256": manifest_hash,
        "quality": quality.model_dump(mode="json"),
        "quality_sha256": _sha256(quality_bytes),
        "run": run.model_dump(mode="json"),
        "run_sha256": _sha256(run_bytes),
        "partition": partition,
        "rows": rows,
        "schema_sha256": _sha256(table.schema.serialize().to_pybytes()),
    }


def _compare_bundles(
    accepted: Mapping[str, object],
    reproduced: Mapping[str, object],
    *,
    expected_count: int,
) -> dict[str, object]:
    accepted_rows = accepted["rows"]
    reproduced_rows = reproduced["rows"]
    assert isinstance(accepted_rows, list) and isinstance(reproduced_rows, list)
    accepted_row_hash = _stable_row_digest(accepted_rows)
    reproduced_row_hash = _stable_row_digest(reproduced_rows)
    accepted_manifest = accepted["manifest"]
    reproduced_manifest = reproduced["manifest"]
    accepted_manifest_mapping = accepted_manifest.model_dump(mode="json")
    reproduced_manifest_mapping = reproduced_manifest.model_dump(mode="json")
    accepted_stable_manifest = _stable_manifest(accepted_manifest_mapping, accepted_row_hash)
    reproduced_stable_manifest = _stable_manifest(reproduced_manifest_mapping, reproduced_row_hash)
    accepted_quality = accepted["quality"]
    reproduced_quality = reproduced["quality"]
    accepted_run = accepted["run"]
    reproduced_run = reproduced["run"]
    if not (
        isinstance(accepted_quality, Mapping)
        and isinstance(reproduced_quality, Mapping)
        and isinstance(accepted_run, Mapping)
        and isinstance(reproduced_run, Mapping)
    ):
        _fault("MANIFEST_SHAPE_REFUSED", "COMPARE", "quality or run manifest is invalid", consumed=True)
    accepted_stable_quality = _stable_mapping(accepted_quality, QUALITY_VOLATILE_FIELDS)
    reproduced_stable_quality = _stable_mapping(reproduced_quality, QUALITY_VOLATILE_FIELDS)
    accepted_stable_run = _stable_mapping(accepted_run, RUN_VOLATILE_FIELDS)
    reproduced_stable_run = _stable_mapping(reproduced_run, RUN_VOLATILE_FIELDS)
    checks = {
        "schema_equal": accepted["schema_sha256"] == reproduced["schema_sha256"],
        "stable_rows_equal": accepted_row_hash == reproduced_row_hash,
        "stable_manifest_equal": accepted_stable_manifest == reproduced_stable_manifest,
        "quality_decisions_equal": accepted_stable_quality == reproduced_stable_quality,
        "run_decisions_equal": accepted_stable_run == reproduced_stable_run,
        "coverage_equal": len(accepted_rows) == len(reproduced_rows) == expected_count,
        "parent_raw_identity_equal": (
            accepted_manifest.parent_snapshot_id
            == reproduced_manifest.parent_snapshot_id
            and accepted_manifest.parent_snapshot_manifest_sha256
            == reproduced_manifest.parent_snapshot_manifest_sha256
        ),
    }
    if not all(checks.values()):
        _fault("STABLE_EQUIVALENCE_REFUSED", "COMPARE", "silver stable equivalence failed", consumed=True)
    accepted_partition = accepted["partition"]
    reproduced_partition = reproduced["partition"]
    assert isinstance(accepted_partition, bytes) and isinstance(reproduced_partition, bytes)
    return {
        "result": "STABLE_EQUIVALENCE_CONFIRMED",
        **checks,
        "record_count": len(accepted_rows),
        "accepted_stable_row_sha256": accepted_row_hash,
        "reproduced_stable_row_sha256": reproduced_row_hash,
        "accepted_stable_manifest_sha256": _sha256(_canonical_json_bytes(accepted_stable_manifest, final_lf=False)),
        "reproduced_stable_manifest_sha256": _sha256(
            _canonical_json_bytes(reproduced_stable_manifest, final_lf=False)
        ),
        "accepted_stable_quality_sha256": _sha256(
            _canonical_json_bytes(accepted_stable_quality, final_lf=False)
        ),
        "reproduced_stable_quality_sha256": _sha256(
            _canonical_json_bytes(reproduced_stable_quality, final_lf=False)
        ),
        "accepted_stable_run_sha256": _sha256(
            _canonical_json_bytes(accepted_stable_run, final_lf=False)
        ),
        "reproduced_stable_run_sha256": _sha256(
            _canonical_json_bytes(reproduced_stable_run, final_lf=False)
        ),
        "accepted_manifest_sha256": accepted["manifest_sha256"],
        "reproduced_manifest_sha256": reproduced["manifest_sha256"],
        "accepted_quality_manifest_sha256": accepted["quality_sha256"],
        "reproduced_quality_manifest_sha256": reproduced["quality_sha256"],
        "accepted_run_manifest_sha256": accepted["run_sha256"],
        "reproduced_run_manifest_sha256": reproduced["run_sha256"],
        "accepted_partition_sha256": _sha256(accepted_partition),
        "reproduced_partition_sha256": _sha256(reproduced_partition),
        "accepted_partition_bytes": len(accepted_partition),
        "reproduced_partition_bytes": len(reproduced_partition),
        "physical_partition_hashes_equal": _sha256(accepted_partition) == _sha256(reproduced_partition),
        "row_volatile_fields": list(ROW_VOLATILE_FIELDS),
        "manifest_volatile_fields": list(MANIFEST_VOLATILE_FIELDS),
        "partition_volatile_fields": list(PARTITION_VOLATILE_FIELDS),
        "quality_volatile_fields": list(QUALITY_VOLATILE_FIELDS),
        "run_volatile_fields": list(RUN_VOLATILE_FIELDS),
    }


class _Clock:
    def __init__(self, value: datetime) -> None:
        self.value = value

    def __call__(self) -> datetime:
        result = self.value
        self.value += timedelta(seconds=1)
        return result


def _write_rehearsal_root(root: Path) -> None:
    if os.path.lexists(root):
        _fault("REHEARSAL_ROOT_COLLISION", "FIXTURE", "rehearsal mini-root exists")
    (root / "docs").mkdir(parents=True)
    (root / "config").mkdir()
    _inspect_in_root_chain(root, label="rehearsal_root")
    _write_new(
        root / "AGENTS.md",
        b"# MRIE Phase 3D disposable reproduction rehearsal root\n",
        label="rehearsal_agents",
    )
    _write_new(
        root / "pyproject.toml",
        b"[project]\nname='mrie-phase3d-rehearsal'\n",
        label="rehearsal_pyproject",
    )
    _write_new(
        root / "docs/ARCHITECTURE_BLUEPRINT.md",
        b"# Disposable Phase 3D rehearsal\n",
        label="rehearsal_architecture",
    )
    _write_new(
        root / "requirements.lock",
        _read_exact_file(
            AUTHORIZED_ROOT / LOCK_RELATIVE,
            maximum=1_000_000,
            label="requirements_lock",
            expected_bytes=LOCK_BYTES,
            expected_sha256=LOCK_SHA256,
        ),
        label="rehearsal_lock",
    )
    config = f"""project:
  name: Market Rotation Intelligence Engine
  abbreviation: MRIE
  authorized_root: '{root}'
environment:
  name: development
  timezone: America/New_York
paths:
  config: config
  data: data
  raw: data/raw
  silver: data/silver
  gold: data/gold
  warehouse: data/warehouse
  quarantine: data/quarantine
  logs: logs
  models: models
  reports: reports
  tasks: tasks
  database: data/warehouse/mrie.duckdb
logging:
  level: INFO
  console_enabled: false
  file_enabled: false
  jsonl_path: logs/mrie.jsonl
  max_bytes: 10000
  backup_count: 1
source:
  provider_id: yahoo_finance
  client_library: yfinance
  provider_endpoint: yfinance.Ticker.history
  mapping_version: mrie.yfinance.v1
  history_basis: LATEST_REVISED_HISTORY
  network_enabled: false
  credential_env_var: null
  allowed_hosts: [query2.finance.yahoo.com]
  allowed_path_prefixes: [/v8/finance/chart/]
  cutoff_time: '21:00:00'
  cutoff_timezone: America/New_York
  max_requests_per_minute: 6
  read_timeout_seconds: 10.0
  max_response_bytes: 25000000
  max_pages: 1
  raw_path: data/raw/yahoo
  retry:
    max_attempts: 3
    base_backoff_seconds: 1.0
    max_backoff_seconds: 8.0
    jitter_seconds: 0.25
"""
    _write_new(
        root / "config/base.yaml",
        config.encode("utf-8"),
        label="rehearsal_config",
    )


def _publish_synthetic_raw(root: Path, deps: Mapping[str, object]) -> str:
    ImmutablePayloadStore = deps["ImmutablePayloadStore"]
    ImmutableManifestStore = deps["ImmutableManifestStore"]
    YFinanceRequestManifest = deps["YFinanceRequestManifest"]
    SourceManifest = deps["SourceManifest"]
    SourceManifestStatus = deps["SourceManifestStatus"]
    SnapshotPartition = deps["SnapshotPartition"]
    QualityManifest = deps["QualityManifest"]
    QualityScope = deps["QualityScope"]
    DispositionCounts = deps["DispositionCounts"]
    QualityRuleResult = deps["QualityRuleResult"]
    QualityRuleDetails = deps["QualityRuleDetails"]
    SnapshotManifest = deps["SnapshotManifest"]
    xnys_sessions = deps["xnys_sessions"]
    sessions = tuple(date(2026, 8, day) for day in (24, 25, 26, 27, 28))
    run_id = "c3b-phase3d-successor-rehearsal"
    snapshot_id = f"snapshot-{run_id}"
    started = datetime(2026, 8, 31, 2, 36, tzinfo=UTC)
    retrieved = datetime(2026, 8, 31, 2, 36, 30, tzinfo=UTC)
    evaluated = datetime(2026, 8, 31, 2, 39, 26, tzinfo=UTC)

    def close(day: date) -> datetime:
        values = xnys_sessions(day, day)
        if len(values) != 1:
            _fault("SYNTHETIC_SESSION_REFUSED", "FIXTURE", "synthetic day is not XNYS")
        return values[0].close_time

    def stamp(day: date) -> int:
        return int(datetime(day.year, day.month, day.day, 13, 30, tzinfo=UTC).timestamp())

    payload_store = ImmutablePayloadStore(root, Path("data/raw/yahoo/responses"))
    manifest_store = ImmutableManifestStore(root, Path("data/raw/yahoo/manifests"))
    partitions = []
    source_ids = []
    for symbol in ("XLK", "XLF", "SPY"):
        opens = [100.0 + index for index in range(len(sessions))]
        events: dict[str, object] = {}
        if symbol == "XLK":
            events["dividends"] = {str(stamp(sessions[-1])): {"amount": 0.25, "date": stamp(sessions[-1])}}
        if symbol == "XLF":
            events["splits"] = {
                str(stamp(sessions[1])): {
                    "date": stamp(sessions[1]),
                    "numerator": 2,
                    "denominator": 1,
                    "splitRatio": "2:1",
                }
            }
        if symbol == "SPY":
            events["capitalGains"] = {str(stamp(sessions[0])): {"amount": 0.5, "date": stamp(sessions[0])}}
        result = {
            "meta": {
                "symbol": symbol,
                "currency": "USD",
                "instrumentType": "ETF",
                "exchangeTimezoneName": "America/New_York",
                "dataGranularity": "1d",
            },
            "timestamp": [stamp(day) for day in sessions],
            "indicators": {
                "quote": [
                    {
                        "open": opens,
                        "high": [value + 2 for value in opens],
                        "low": [value - 1 for value in opens],
                        "close": [value + 1 for value in opens],
                        "volume": [
                            1_000_000 + index for index in range(len(opens))
                        ],
                    }
                ],
                "adjclose": [{"adjclose": [value + 0.5 for value in opens]}],
            },
        }
        if events:
            result["events"] = events
        payload = _canonical_json_bytes({"chart": {"result": [result], "error": None}}, final_lf=False)
        stored = payload_store.write(payload)
        request_id = f"request-{run_id}-{symbol.lower()}"
        manifest_store.publish(
            YFinanceRequestManifest(
                request_manifest_id=request_id,
                run_id=run_id,
                symbol=symbol,
                start=sessions[0],
                end=sessions[-1] + timedelta(days=1),
                read_timeout_seconds=10.0,
                max_response_bytes=25_000_000,
                max_attempts=3,
                max_requests_per_minute=6,
                safe_request_identity=(
                    f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
                ),
                requested_at=started,
                created_at=started,
            )
        )
        source_id = f"source-{run_id}-{symbol.lower()}-attempt-1-complete"
        manifest_store.publish(
            SourceManifest(
                source_manifest_id=source_id,
                source_name="Synthetic Yahoo-shaped fixture",
                source_version="1",
                source_type="SYNTHETIC_TEST",
                request_or_document_identity=request_id,
                retrieval_started_at=started,
                retrieval_time=retrieved,
                coverage_start=close(sessions[0]),
                coverage_end=close(sessions[-1]),
                publication_time=None,
                content_sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=len(sessions),
                source_schema_version="yahoo.finance.chart.v8.raw_json",
                schema_mapping_version="mrie.yfinance.v1",
                licensing_status="SYNTHETIC_ONLY",
                licensing_notes="Disposable synthetic fixture.",
                retention_constraints=("PROJECT_LOCAL_RESEARCH_ONLY",),
                run_id=run_id,
                status=SourceManifestStatus.COMPLETE,
                created_at=retrieved,
            )
        )
        source_ids.append(source_id)
        partitions.append(
            SnapshotPartition(
                path=stored.path.relative_to(root).as_posix(),
                sha256=stored.content_sha256,
                byte_count=stored.byte_count,
                record_count=len(sessions),
                schema_version="yahoo.finance.chart.v8.raw_json",
                min_event_time=close(sessions[0]),
                max_event_time=close(sessions[-1]),
                min_availability_time=retrieved,
                max_availability_time=retrieved,
            )
        )
    records = 15
    quality = QualityManifest(
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated,
        data_cutoff_at=close(sessions[-1]),
        scope=QualityScope(
            dataset="synthetic_raw",
            fields=("open", "close"),
            instruments=("XLK", "XLF", "SPY"),
            session_dates=sessions,
        ),
        expected_record_count=records,
        observed_record_count=records,
        disposition_counts=DispositionCounts(
            ACCEPT=0,
            ACCEPT_WITH_WARNING=records,
            QUARANTINE=0,
            REJECT=0,
        ),
        flag_counts=(),
        rule_results=(
            QualityRuleResult(
                rule_id="availability.inferred",
                status="WARN",
                affected_count=records,
                details=QualityRuleDetails(summary="synthetic"),
            ),
        ),
        thresholds_fingerprint="synthetic",
        exceptions=(),
        final_state="WARN",
    )
    manifest_store.publish(quality)
    manifest_store.publish(
        SnapshotManifest(
            snapshot_id=snapshot_id,
            run_id=run_id,
            code_identity="synthetic-acquisition",
            configuration_fingerprint="synthetic",
            data_cutoff_at=close(sessions[-1]),
            decision_eligible_at=evaluated,
            universe_version_id="mrie.core19.v1",
            source_manifest_ids=tuple(source_ids),
            partitions=tuple(partitions),
            quality_manifest_id=quality.quality_manifest_id,
            quality_state="WARN",
            publication_status="COMPLETE",
            created_at=evaluated,
        )
    )
    return snapshot_id


def _dependencies() -> dict[str, object]:
    modules = {
        "settings": importlib.import_module("mrie.settings"),
        "publish": importlib.import_module("mrie.silver.publish"),
        "silver_manifests": importlib.import_module("mrie.silver.manifests"),
        "normalize": importlib.import_module("mrie.silver.normalize"),
        "paths": importlib.import_module("mrie.paths"),
        "source_manifests": importlib.import_module("mrie.sources.manifests"),
        "models": importlib.import_module("mrie.sources.models"),
        "storage": importlib.import_module("mrie.sources.storage"),
        "verification": importlib.import_module("mrie.sources.verification"),
        "calendar": importlib.import_module("mrie.sources.calendar"),
        "yaml": importlib.import_module("yaml"),
    }
    return {
        "Settings": modules["settings"].Settings,
        "yaml_safe_load": modules["yaml"].safe_load,
        "build_silver_snapshot": modules["publish"].build_silver_snapshot,
        "verify_silver_snapshot": modules["publish"].verify_silver_snapshot,
        "load_silver_snapshot_manifest": modules["silver_manifests"].load_silver_snapshot_manifest,
        "read_observation_table": modules["normalize"].read_observation_table,
        "safe_read_bytes": modules["paths"].safe_read_bytes,
        "canonical_manifest_bytes": modules["source_manifests"].canonical_manifest_bytes,
        "QualityManifest": modules["source_manifests"].QualityManifest,
        "RunManifest": modules["source_manifests"].RunManifest,
        "ImmutableManifestStore": modules["source_manifests"].ImmutableManifestStore,
        "YFinanceRequestManifest": modules["source_manifests"].YFinanceRequestManifest,
        "SnapshotPartition": modules["source_manifests"].SnapshotPartition,
        "QualityScope": modules["source_manifests"].QualityScope,
        "DispositionCounts": modules["source_manifests"].DispositionCounts,
        "QualityRuleResult": modules["source_manifests"].QualityRuleResult,
        "QualityRuleDetails": modules["source_manifests"].QualityRuleDetails,
        "SnapshotManifest": modules["source_manifests"].SnapshotManifest,
        "SourceManifest": modules["models"].SourceManifest,
        "SourceManifestStatus": modules["models"].SourceManifestStatus,
        "ImmutablePayloadStore": modules["storage"].ImmutablePayloadStore,
        "verify_raw_inventory": modules["verification"].verify_raw_inventory,
        "xnys_sessions": modules["calendar"].xnys_sessions,
    }


def _settings_with_silver(settings: object, path: Path) -> object:
    return settings.model_copy(update={"paths": settings.paths.model_copy(update={"silver": path})})


def _settings_from_config(
    root: Path,
    config_path: Path,
    deps: Mapping[str, object],
    *,
    expected_bytes: int | None = None,
    expected_sha256: str | None = None,
) -> object:
    payload = _read_exact_file(
        config_path,
        maximum=100_000,
        label="settings_config",
        expected_bytes=expected_bytes,
        expected_sha256=expected_sha256,
    )
    try:
        decoded = payload.decode("utf-8")
        mapping = deps["yaml_safe_load"](decoded)
        settings = deps["Settings"].model_validate(mapping)
    except Exception as exc:
        raise ReproductionFault(
            "SETTINGS_VALIDATION_REFUSED",
            "SETTINGS",
            type(exc).__name__,
            authority_consumed=True,
        ) from exc
    if (
        Path(os.path.abspath(settings.project.authorized_root)) != Path(os.path.abspath(root))
        or settings.source.network_enabled is not False
        or settings.source.credential_env_var is not None
    ):
        _fault("SETTINGS_BOUNDARY_REFUSED", "SETTINGS", "settings boundary differs", consumed=True)
    return settings


def _live_reference_identity(deps: Mapping[str, object]) -> dict[str, object]:
    verify_raw = deps["verify_raw_inventory"]
    raw_report = verify_raw(AUTHORIZED_ROOT, Path("data/raw/yahoo"))
    if (
        raw_report.status != "PASS"
        or raw_report.file_count != RAW_FILE_COUNT
        or raw_report.byte_total != RAW_BYTE_TOTAL
        or raw_report.aggregate_sha256 != RAW_AGGREGATE_SHA256
    ):
        _fault("RAW_INVENTORY_REFUSED", "PROTECTED_READ", "accepted raw inventory differs", consumed=True)
    accepted_dir = AUTHORIZED_ROOT / "data" / "silver" / ACCEPTED_SILVER_SNAPSHOT_ID
    bundle = _load_silver_bundle(AUTHORIZED_ROOT, accepted_dir, deps)
    if (
        bundle["manifest_sha256"] != ACCEPTED_SILVER_MANIFEST_SHA256
        or len(bundle["partition"]) != ACCEPTED_SILVER_PARTITION_BYTES
        or _sha256(bundle["partition"]) != ACCEPTED_SILVER_PARTITION_SHA256
        or len(bundle["rows"]) != ACCEPTED_RECORD_COUNT
    ):
        _fault("ACCEPTED_SILVER_REFUSED", "PROTECTED_READ", "accepted silver differs", consumed=True)
    return {
        "raw": {
            "file_count": raw_report.file_count,
            "byte_total": raw_report.byte_total,
            "aggregate_sha256": raw_report.aggregate_sha256,
        },
        "silver": {
            "manifest_sha256": bundle["manifest_sha256"],
            "quality_manifest_sha256": bundle["quality_sha256"],
            "run_manifest_sha256": bundle["run_sha256"],
            "partition_bytes": len(bundle["partition"]),
            "partition_sha256": _sha256(bundle["partition"]),
            "record_count": len(bundle["rows"]),
            "schema_sha256": bundle["schema_sha256"],
        },
        "bundle": bundle,
    }


def _worker(worker_action_id: str, worker_plan_sha256: str) -> int:
    if ACTION_ID_RE.fullmatch(worker_action_id) is None:
        _fault("WORKER_ACTION_ID_REFUSED", "WORKER_GATE", "worker action identifier is invalid")
    scratch = _rooted(
        f"build/phase3d-reproduction-successor/{worker_action_id}",
        label="worker_scratch",
    )
    evidence = scratch / "evidence"
    worker_plan_path = evidence / "worker-plan.json"
    worker_value, _ = _load_json(
        worker_plan_path,
        maximum=4_000_000,
        label="worker_plan",
        expected_sha256=worker_plan_sha256,
    )
    worker_plan = _closed_object(worker_value, WORKER_PLAN_KEYS, label="worker_plan")
    if (
        worker_plan["schema"] != "mrie.phase3d.silver_reproduction_successor.worker_plan.v2"
        or worker_plan["action_id"] != worker_action_id
        or type(worker_plan["controller_pid"]) is not int
        or worker_plan["controller_pid"] != os.getppid()
    ):
        _fault("WORKER_PARENT_BINDING_REFUSED", "WORKER_GATE", "worker parent binding differs")
    if (
        type(worker_plan["deadline_epoch_seconds"]) is not int
        or int(worker_plan["deadline_epoch_seconds"]) <= int(time.time())
    ):
        _fault("WORKER_DEADLINE_REFUSED", "WORKER_GATE", "worker deadline expired")
    authority_plan_path = _rooted(
        worker_plan["authority_plan_path"],
        label="worker_authority_plan",
    )
    expected_authority_path = _rooted(
        f"reports/phase3d-reproduction-authorities/{worker_action_id}.plan.json",
        label="expected_worker_authority_plan",
    )
    if authority_plan_path != expected_authority_path:
        _fault("WORKER_AUTHORITY_PATH_REFUSED", "WORKER_GATE", "authority path differs")
    authority_value, authority_payload = _load_json(
        authority_plan_path,
        maximum=MAX_PLAN_BYTES,
        label="worker_authority_plan",
        expected_sha256=str(worker_plan["authority_plan_sha256"]),
    )
    plan = _validate_plan(authority_value, expected_mode=PUBLIC_MODE)
    if plan["action_id"] != worker_action_id or _sha256(authority_payload) != worker_plan["authority_plan_sha256"]:
        _fault("WORKER_AUTHORITY_BINDING_REFUSED", "WORKER_GATE", "authority bytes differ")
    if int(worker_plan["deadline_epoch_seconds"]) > int(
        _parse_utc(plan["expires_at_utc"], label="expires_at_utc").timestamp()
    ):
        _fault("WORKER_DEADLINE_REFUSED", "WORKER_GATE", "worker deadline exceeds authority")

    def evidence_identity(value: object, *, label: str) -> tuple[dict[str, object], Path]:
        item = _closed_object(value, ("path", "bytes", "sha256"), label=label)
        path = _rooted(item["path"], label=f"{label}.path")
        size = _exact_int(item["bytes"], minimum=1, maximum=20_000_000, label=f"{label}.bytes")
        digest = _exact_string(item["sha256"], label=f"{label}.sha256", maximum=64)
        if SHA256_RE.fullmatch(digest) is None:
            _fault("WORKER_EVIDENCE_HASH_REFUSED", "WORKER_GATE", f"{label} hash is invalid")
        _read_exact_file(path, maximum=20_000_000, label=label, expected_bytes=size, expected_sha256=digest)
        return item, path

    _, consumption_path = evidence_identity(
        worker_plan["authority_consumption"],
        label="authority_consumption",
    )
    consumption_value, _ = _load_json(
        consumption_path,
        maximum=100_000,
        label="authority_consumption",
    )
    consumption = _closed_object(
        consumption_value,
        LAUNCH_CONSUMPTION_KEYS,
        label="authority_consumption",
    )
    if (
        consumption_path
        != _rooted(
            f"reports/phase3d-reproduction-authorities/{worker_action_id}.consumed.json",
            label="expected_launch_consumption",
        )
        or consumption["schema"]
        != "mrie.phase3d.silver_reproduction_successor.launch_consumption.v1"
        or consumption["action_id"] != worker_action_id
        or consumption["mode"] != PUBLIC_MODE
        or consumption["consumption_point"]
        != "BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT"
        or consumption["automatic_retry"] is not False
        or _parse_utc(consumption["consumed_at_utc"], label="consumed_at_utc")
        < _parse_utc(plan["accepted_at_utc"], label="accepted_at_utc")
    ):
        _fault("WORKER_CONSUMPTION_REFUSED", "WORKER_GATE", "authority consumption differs")
    _, lease_path = evidence_identity(worker_plan["lease"], label="controller_lease")
    lease_value, _ = _load_json(lease_path, maximum=100_000, label="controller_lease")
    nonce = _exact_string(worker_plan["controller_nonce"], label="controller_nonce", maximum=64)
    lease = _closed_object(
        lease_value,
        ("schema", "action_id", "controller_pid", "nonce_sha256"),
        label="controller_lease",
    )
    if (
        lease_path != evidence / "controller-lease.json"
        or re.fullmatch(r"[0-9a-f]{64}", nonce) is None
        or lease["schema"]
        != "mrie.phase3d.silver_reproduction_successor.controller_lease.v1"
        or lease["action_id"] != worker_action_id
        or lease["controller_pid"] != os.getppid()
        or lease["nonce_sha256"] != _sha256(nonce.encode("ascii"))
    ):
        _fault("WORKER_LEASE_REFUSED", "WORKER_GATE", "controller lease differs")
    runtime_python = _rooted(worker_plan["runtime_python"], label="worker_runtime")
    expected_runtime = scratch / "runtime" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if runtime_python != expected_runtime or Path(sys.executable).resolve() != runtime_python.resolve():
        _fault("WORKER_RUNTIME_PATH_REFUSED", "WORKER_GATE", "worker runtime differs")
    runtime_payload = _read_exact_file(
        runtime_python,
        maximum=100_000_000,
        label="worker_runtime",
        expected_bytes=_exact_int(
            worker_plan["runtime_python_bytes"],
            minimum=1,
            maximum=100_000_000,
            label="runtime_python_bytes",
        ),
        expected_sha256=_exact_string(worker_plan["runtime_python_sha256"], label="runtime_python_sha256", maximum=64),
    )
    if _sha256(runtime_payload) != worker_plan["runtime_python_sha256"]:
        _fault("WORKER_RUNTIME_HASH_REFUSED", "WORKER_GATE", "worker runtime hash differs")
    static_inputs = _verify_static_identities(plan)
    if worker_plan["static_inputs"] != {
        **static_inputs,
        "base_runtime": _verify_runtime_identity(plan, require_caller=False),
    }:
        _fault("WORKER_STATIC_INPUT_REFUSED", "WORKER_GATE", "worker static inputs differ")
    source_manifest, _ = _load_source_manifest(plan)
    site_packages = scratch / "runtime" / "Lib" / "site-packages"
    installed_source = _verify_installed_source(source_manifest, site_packages)
    if installed_source != worker_plan["installed_source"]:
        _fault("WORKER_INSTALLED_SOURCE_REFUSED", "WORKER_GATE", "installed source evidence differs")
    wheel = worker_plan["wheel"]
    _, wheel_path = evidence_identity(wheel, label="worker_wheel")
    if wheel_path.suffix.casefold() != ".whl" or not _inside(scratch / "wheels", wheel_path):
        _fault("WORKER_WHEEL_PATH_REFUSED", "WORKER_GATE", "worker wheel path differs")
    source_inventory = worker_plan["source_inventory"]
    if source_inventory != {
        "file_count": SOURCE_FILE_COUNT,
        "total_bytes": SOURCE_BYTE_TOTAL,
        "files_sha256": SOURCE_FILES_SHA256,
    }:
        _fault("WORKER_SOURCE_INVENTORY_REFUSED", "WORKER_GATE", "source inventory differs")
    commands = worker_plan["controller_commands"]
    expected_labels = ["venv", "locked-install", "wheel-build", "project-install", "pip-check"]
    if not isinstance(commands, list) or [
        item.get("label") for item in commands if isinstance(item, dict)
    ] != expected_labels:
        _fault("WORKER_COMMAND_LEDGER_REFUSED", "WORKER_GATE", "controller command ledger differs")
    base_python = str(Path(str(plan["runtime"]["base_python_path"])))
    runtime_root = scratch / "runtime"
    wheels = scratch / "wheels"
    source_root = scratch / "source"
    expected_argvs = {
        "venv": [base_python, "-I", "-m", "venv", str(runtime_root)],
        "locked-install": [
            str(runtime_python),
            "-I",
            "-m",
            "pip",
            "install",
            "--no-cache-dir",
            "--disable-pip-version-check",
            "--no-input",
            "--retries",
            "0",
            "--resume-retries",
            "0",
            "--require-hashes",
            "--only-binary=:all:",
            "--index-url",
            ALLOWED_INDEX_URL,
            "-r",
            str(AUTHORIZED_ROOT / LOCK_RELATIVE),
        ],
        "wheel-build": [
            str(runtime_python),
            "-I",
            "-m",
            "build",
            "--wheel",
            "--no-isolation",
            "--outdir",
            str(wheels),
            str(source_root),
        ],
        "project-install": [
            str(runtime_python),
            "-I",
            "-m",
            "pip",
            "install",
            "--no-cache-dir",
            "--disable-pip-version-check",
            "--no-input",
            "--no-deps",
            "--no-compile",
            str(wheel_path),
        ],
        "pip-check": [str(runtime_python), "-I", "-m", "pip", "check"],
    }
    for item in commands:
        label = str(item.get("label")) if isinstance(item, dict) else ""
        capture_prefix = (
            f"build/phase3d-reproduction-successor/{worker_action_id}"
            f"/evidence/captures/{label}"
        )
        stdout_relative = f"{capture_prefix}.stdout.bin"
        stderr_relative = f"{capture_prefix}.stderr.bin"
        if (
            not isinstance(item, dict)
            or set(item) != set(CommandResult.__dataclass_fields__)
            or item.get("argv") != expected_argvs.get(label)
            or type(item.get("returncode")) is not int
            or item.get("returncode") != 0
            or item.get("termination") != "EXITED"
            or item.get("capture_handles_closed") is not True
            or item.get("stdout_path") != stdout_relative
            or item.get("stderr_path") != stderr_relative
            or type(item.get("stdout_bytes")) is not int
            or type(item.get("stderr_bytes")) is not int
            or not 0 <= int(item["stdout_bytes"]) <= int(plan["capture_limit_bytes"])
            or not 0 <= int(item["stderr_bytes"]) <= int(plan["capture_limit_bytes"])
            or SHA256_RE.fullmatch(str(item.get("stdout_sha256"))) is None
            or SHA256_RE.fullmatch(str(item.get("stderr_sha256"))) is None
            or isinstance(item.get("elapsed_seconds"), bool)
            or not isinstance(item.get("elapsed_seconds"), (int, float))
            or not 0 <= float(item["elapsed_seconds"]) <= float(plan["deadline_seconds"]) + 10.0
        ):
            _fault("WORKER_COMMAND_RESULT_REFUSED", "WORKER_GATE", "controller command result differs")
        for stream in ("stdout", "stderr"):
            _read_exact_file(
                _rooted(item[f"{stream}_path"], label=f"{label}.{stream}.path"),
                maximum=int(plan["capture_limit_bytes"]),
                label=f"{label}.{stream}",
                expected_bytes=int(item[f"{stream}_bytes"]),
                expected_sha256=str(item[f"{stream}_sha256"]),
                minimum=0,
            )
    worker_result_path = _rooted(worker_plan["worker_result_path"], label="worker_result_path")
    if worker_result_path != evidence / "worker-result.json" or os.path.lexists(worker_result_path):
        _fault("WORKER_RESULT_PATH_REFUSED", "WORKER_GATE", "worker result path differs")
    _write_new(
        evidence / "worker-started.json",
        _canonical_json_bytes(
            {
                "schema": "mrie.phase3d.silver_reproduction_successor.worker_started.v1",
                "action_id": worker_action_id,
                "controller_pid": os.getppid(),
                "nonce_sha256": _sha256(nonce.encode("ascii")),
            }
        ),
        label="worker_started",
    )
    socket.socket = _NetworkDeniedSocket
    socket.create_connection = _worker_network_refused
    socket.getaddrinfo = _worker_network_refused
    socket.gethostbyname = _worker_network_refused
    socket.gethostbyname_ex = _worker_network_refused
    subprocess.Popen = _worker_process_refused
    subprocess.run = _worker_process_refused
    subprocess.call = _worker_process_refused
    subprocess.check_call = _worker_process_refused
    subprocess.check_output = _worker_process_refused
    if any(name == "mrie" or name.startswith("mrie.") for name in sys.modules):
        _fault(
            "WORKER_PRELOADED_PROJECT_MODULE_REFUSED",
            "WORKER_GATE",
            "project modules were loaded before the worker gate",
            consumed=True,
        )
    if any(
        _inside(AUTHORIZED_ROOT, Path(os.path.abspath(item)))
        for item in sys.path
        if item
    ):
        _fault(
            "WORKER_PRE_GATE_IMPORT_PATH_REFUSED",
            "WORKER_GATE",
            "an in-root import path existed before the worker gate",
            consumed=True,
        )
    sys.path.insert(0, str(site_packages))
    importlib.invalidate_caches()
    started = datetime.now(UTC)
    rehearsal: dict[str, object] | None = None
    live_reproduction: dict[str, object] | None = None
    before: dict[str, object] | None = None
    after: dict[str, object] | None = None

    def result_value(
        *,
        status: str,
        stage: str,
        reason_code: str | None,
    ) -> dict[str, object]:
        value = {
            "schema": "mrie.phase3d.silver_reproduction_successor.worker_result.v2",
            "action_id": worker_action_id,
            "mode": PUBLIC_MODE,
            "reproduction_id": plan["reproduction_id"],
            "status": status,
            "stage": stage,
            "reason_code": reason_code,
            "authority_disposition": "CONSUMED",
            "rehearsal": rehearsal,
            "live_reproduction": live_reproduction,
            "reference_before": before,
            "reference_after": after,
            "hard_exclusions": HARD_EXCLUSIONS,
            "failure_material_disposition": (
                "NOT_APPLICABLE" if status == "PASS_CANDIDATE" else "IMMUTABLE_REVIEW_REQUIRED"
            ),
            "retry_disposition": "NO_AUTOMATIC_RETRY",
            "started_at_utc": started.isoformat().replace("+00:00", "Z"),
            "completed_at_utc": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        }
        return _closed_object(value, WORKER_RESULT_KEYS, label="worker_result")

    try:
        deps = _dependencies()
        _verify_loaded_project_modules(source_manifest, site_packages)
        build = deps["build_silver_snapshot"]
        verify = deps["verify_silver_snapshot"]
        mini = scratch / "rehearsal-project"
        _write_rehearsal_root(mini)
        raw_snapshot = _publish_synthetic_raw(mini, deps)
        rehearsal_settings = _settings_from_config(mini, mini / "config/base.yaml", deps)
        accepted_settings = _settings_with_silver(rehearsal_settings, Path("data/silver/accepted"))
        reproduced_settings = _settings_with_silver(
            rehearsal_settings,
            Path("data/silver/reproductions") / str(plan["reproduction_id"]),
        )
        accepted_result = build(
            accepted_settings,
            raw_snapshot,
            code_identity="accepted-synthetic-reference",
            clock=_Clock(datetime(2026, 9, 6, 12, 0, tzinfo=UTC)),
        )
        reproduced_result = build(
            reproduced_settings,
            raw_snapshot,
            code_identity=f"successor-{SOURCE_FILES_SHA256}",
            clock=_Clock(datetime(2026, 9, 6, 13, 0, tzinfo=UTC)),
        )
        if (
            accepted_result.record_count != REHEARSAL_RECORD_COUNT
            or reproduced_result.record_count != REHEARSAL_RECORD_COUNT
            or reproduced_result.directory.parent
            != _rooted(plan["rehearsal_output_root"], label="rehearsal_output_root")
        ):
            _fault("REHEARSAL_COVERAGE_REFUSED", "REHEARSAL", "rehearsal coverage differs", consumed=True)
        accepted_bundle = _load_silver_bundle(mini, accepted_result.directory, deps)
        reproduced_bundle = _load_silver_bundle(mini, reproduced_result.directory, deps)
        accepted_verification = verify(mini, accepted_settings.paths.silver, accepted_result.snapshot_id)
        reproduced_verification = verify(mini, reproduced_settings.paths.silver, reproduced_result.snapshot_id)
        if (
            accepted_verification.status != "PASS"
            or reproduced_verification.status != "PASS"
            or accepted_verification.record_count != REHEARSAL_RECORD_COUNT
            or reproduced_verification.record_count != REHEARSAL_RECORD_COUNT
        ):
            _fault("REHEARSAL_VERIFICATION_REFUSED", "REHEARSAL", "rehearsal did not verify", consumed=True)
        rehearsal_equivalence = _compare_bundles(
            accepted_bundle,
            reproduced_bundle,
            expected_count=REHEARSAL_RECORD_COUNT,
        )
        rehearsal = {
            "status": "PASS",
            "record_count": REHEARSAL_RECORD_COUNT,
            "accepted_verification": accepted_verification.as_dict(),
            "reproduced_verification": reproduced_verification.as_dict(),
            "stable_equivalence": rehearsal_equivalence,
        }

        settings = _settings_from_config(
            AUTHORIZED_ROOT,
            AUTHORIZED_ROOT / CONFIG_RELATIVE,
            deps,
            expected_bytes=CONFIG_BYTES,
            expected_sha256=CONFIG_SHA256,
        )
        if os.path.lexists(_rooted(plan["output_root"], label="live_output_root")):
            _fault("LIVE_OUTPUT_COLLISION", "LIVE_PREFLIGHT", "live output already exists", consumed=True)
        before_state = _live_reference_identity(deps)
        accepted_live = before_state["bundle"]
        before = {"raw": before_state["raw"], "silver": before_state["silver"]}
        output_base = Path("data/silver/reproductions") / str(plan["reproduction_id"])
        live_settings = _settings_with_silver(settings, output_base)
        live_result = build(
            live_settings,
            RAW_SNAPSHOT_ID,
            code_identity=f"successor-{SOURCE_FILES_SHA256}",
        )
        if live_result.directory.parent != _rooted(plan["output_root"], label="live_output_root"):
            _fault("LIVE_OUTPUT_BINDING_REFUSED", "LIVE_BUILD", "live output path differs", consumed=True)
        live_bundle = _load_silver_bundle(AUTHORIZED_ROOT, live_result.directory, deps)
        live_verification = verify(
            AUTHORIZED_ROOT,
            live_settings.paths.silver,
            live_result.snapshot_id,
        )
        if live_verification.status != "PASS" or live_verification.record_count != ACCEPTED_RECORD_COUNT:
            _fault("LIVE_VERIFICATION_REFUSED", "LIVE_VERIFY", "live reproduction did not verify", consumed=True)
        live_equivalence = _compare_bundles(
            accepted_live,
            live_bundle,
            expected_count=ACCEPTED_RECORD_COUNT,
        )
        after_state = _live_reference_identity(deps)
        after = {"raw": after_state["raw"], "silver": after_state["silver"]}
        if before != after:
            _fault("REFERENCE_DRIFT_REFUSED", "POST_READBACK", "accepted references changed", consumed=True)
        live_reproduction = {
            "status": "PASS",
            "output_directory": live_result.directory.relative_to(AUTHORIZED_ROOT).as_posix(),
            "snapshot_id": live_result.snapshot_id,
            "manifest_sha256": live_result.snapshot_manifest_sha256,
            "partition_sha256": live_result.partition_sha256,
            "record_count": live_result.record_count,
            "quality_state": live_result.quality_state,
            "verification": live_verification.as_dict(),
            "stable_equivalence": live_equivalence,
        }
        _write_new(
            worker_result_path,
            _canonical_json_bytes(
                result_value(status="PASS_CANDIDATE", stage="COMPLETE", reason_code=None)
            ),
            label="worker_result",
        )
        return 0
    except Exception as raw_exc:
        exc = (
            raw_exc
            if isinstance(raw_exc, ReproductionFault)
            else ReproductionFault(
                "UNEXPECTED_WORKER_REFUSAL",
                "WORKER",
                type(raw_exc).__name__,
                authority_consumed=True,
            )
        )
        try:
            _write_new(
                worker_result_path,
                _canonical_json_bytes(
                    result_value(status="REFUSED", stage=exc.stage, reason_code=exc.code)
                ),
                label="worker_result",
            )
        except Exception:
            pass
        return 2


def _failure_record(exc: ReproductionFault, *, mode: str | None) -> dict[str, object]:
    return {
        "schema": "mrie.phase3d.silver_reproduction_successor.refusal.v1",
        "status": "REFUSED",
        "mode": mode or "UNRESOLVED",
        "stage": exc.stage,
        "reason_code": exc.code,
        "authority_disposition": "CONSUMED_OR_UNPROVABLE" if exc.authority_consumed else "NOT_CONSUMED",
        "output_disposition": "RETAINED_IF_MATERIALIZED",
        "failure_material_disposition": "IMMUTABLE_REVIEW_REQUIRED",
        "cleanup_disposition": "NO_AUTOMATIC_DELETION",
        "retry_disposition": "NO_AUTOMATIC_RETRY",
    }


class _ClosedArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        _fault("ARGUMENT_PARSE_REFUSED", "ARGUMENTS", message)


def _parser() -> argparse.ArgumentParser:
    parser = _ClosedArgumentParser(allow_abbrev=False, add_help=False)
    parser.add_argument("--action-id")
    parser.add_argument("--authority-plan-sha256")
    parser.add_argument("--worker-action-id")
    parser.add_argument("--worker-plan-sha256")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    mode: str | None = None
    try:
        args = _parser().parse_args(argv)
        if args.worker_action_id or args.worker_plan_sha256:
            if any((args.action_id, args.authority_plan_sha256)):
                _fault("WORKER_ARGUMENT_MIX_REFUSED", "ARGUMENTS", "worker and public arguments were mixed")
            if (
                not args.worker_action_id
                or ACTION_ID_RE.fullmatch(args.worker_action_id) is None
                or not args.worker_plan_sha256
                or SHA256_RE.fullmatch(args.worker_plan_sha256) is None
            ):
                _fault("WORKER_ARGUMENT_REFUSED", "ARGUMENTS", "worker arguments are incomplete")
            mode = "PRIVATE_WORKER"
            return _worker(args.worker_action_id, args.worker_plan_sha256)
        if (
            not args.action_id
            or ACTION_ID_RE.fullmatch(args.action_id) is None
            or not args.authority_plan_sha256
            or SHA256_RE.fullmatch(args.authority_plan_sha256) is None
        ):
            _fault("PUBLIC_ARGUMENT_REFUSED", "ARGUMENTS", "public arguments are incomplete")
        mode = PUBLIC_MODE
        return _controller(args.action_id, args.authority_plan_sha256)
    except ReproductionFault as exc:
        if not exc.authority_consumed:
            exc = ReproductionFault(
                exc.code,
                exc.stage,
                str(exc),
                authority_consumed=True,
            )
        record = _failure_record(exc, mode=mode)
        sys.stdout.buffer.write(_canonical_json_bytes(record))
        return 2
    except Exception as raw_exc:
        exc = ReproductionFault(
            "UNEXPECTED_ENTRY_REFUSAL",
            "ENTRY",
            type(raw_exc).__name__,
            authority_consumed=True,
        )
        sys.stdout.buffer.write(_canonical_json_bytes(_failure_record(exc, mode=mode)))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
