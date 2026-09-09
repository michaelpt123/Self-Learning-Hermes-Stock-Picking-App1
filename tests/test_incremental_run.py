"""Offline adversarial proof for the future frozen IR-R1 RUN composition."""

from __future__ import annotations

import hashlib
import importlib.machinery
import json
import os
import stat
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from dataclasses import replace as dataclass_replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any, cast
from zoneinfo import ZoneInfo

import pytest

import mrie.sources.incremental_run as incremental_run_module
import mrie.sources.verification as verification_module
import mrie.sources.yfinance_live as yfinance_live_module
from mrie.errors import (
    ImmutableWriteError,
    SourceAccessNotAuthorizedError,
    SourceRequestError,
    SourceResponseError,
)
from mrie.paths import AUTHORIZED_ROOT
from mrie.settings import Settings, load_settings
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    AdapterOutcome,
    AttemptLedgerRecoveryKind,
    EgressDisposition,
    ImmutableAttemptLedger,
    endpoint_identity_for,
)
from mrie.sources.calendar import XNYSSession, xnys_sessions
from mrie.sources.incremental_acquisition import (
    GovernedIncrementalHistoryClient,
    IncrementalAcquisitionMode,
    IncrementalAcquisitionPlan,
    IncrementalDestinationMode,
    build_incremental_plan,
)
from mrie.sources.incremental_rehearsal import (
    FROZEN_HISTORY_START,
    FROZEN_PARENT_CUTOFF,
    IncrementalRawDestination,
    IncrementalRehearsalPolicy,
    InstrumentPublication,
    PendingHistoryLike,
    _DeterministicClock,
    _fixture_documents,
    _PublishedGraph,
    _synthetic_pending,
)
from mrie.sources.incremental_run import (
    IR_R1_ACCEPTED_DESIGN_COMMIT,
    IR_R1_ALLOWED_HOSTS,
    IR_R1_ALLOWED_PATHS,
    IR_R1_AUTHORITY_HOOK,
    IR_R1_AUTHORITY_RELATIVE_PATH,
    IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH,
    IR_R1_PARENT_SNAPSHOT_SHA256,
    IR_R1_RAW_DESTINATION,
    IR_R1_UNIVERSE_SHA256,
    IR_R1_USER_AUTHORIZATION_RELATIVE_PATH,
    FrozenIRR1Authority,
    IRR1IndependentReviewRecord,
    IRR1RetryPolicy,
    IRR1UserAuthorizationRecord,
    LiveIncrementalRawDestination,
    ValidatedIRR1Authority,
    canonical_ir_r1_authority_bytes,
    canonical_ir_r1_review_bytes,
    canonical_ir_r1_user_authorization_bytes,
    ir_r1_execution_scope_sha256,
    run_authorized_incremental_acquisition,
    validate_ir_r1_cli_authority,
)
from mrie.sources.manifests import (
    ChildSnapshotManifest,
    ImmutableManifestStore,
    ManifestKind,
    QualityManifest,
    RunManifest,
    YFinanceRequestManifest,
)
from mrie.sources.models import HistoryRequest, ProviderPage, SourceClientMode, SourceManifestStatus
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.verification import (
    ADMITTED_RAW_BASELINE_ID,
    ADMITTED_RAW_INVENTORY,
    ADMITTED_RAW_SNAPSHOT_ID,
    PublishedRawInventorySet,
    RawInventoryActivationMode,
    RawInventoryReport,
    RawUnionInventoryManifest,
    RawVintageInventoryManifest,
    build_raw_vintage_inventory,
    inventory_raw_tree,
    publish_versioned_raw_inventory,
    raw_inventory_file_identities,
)
from mrie.sources.yfinance_live import (
    GovernedYahooSession,
    LiveYFinanceClientConfig,
    YahooChartReceipt,
    YFinanceLiveClient,
)
from tests.support import SYNTHETIC_IR_R1_CONTROLLER_BYTES, create_governed_root

NOW = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)
CUTOFF = date(2026, 9, 4)
RUN_ID = "ir-r1-offline-proof-20260904"
AUTHORIZATION_SHA256 = "A" * 64
REVIEW_SHA256 = "B" * 64
CONFIGURATION_SHA256 = "C" * 64
LOCK_SHA256 = "D" * 64
IMPLEMENTATION_COMMIT = "e" * 40
PYTHON_EXECUTABLE_SHA256 = "2" * 64
DEPENDENCY_RUNTIME_SHA256 = "3" * 64
PYTHON_RUNTIME_SHA256 = "4" * 64
RUNTIME_CLOSURE_IDENTITY = (
    incremental_run_module.IR_R1_RUNTIME_CLOSURE_SCHEMA_VERSION,
    incremental_run_module.IR_R1_RUNTIME_CLOSURE_SHA256,
    incremental_run_module.IR_R1_RUNTIME_CLOSURE_ENTRY_COUNT,
)
BOOTSTRAP_ATTESTATION_SHA256 = "5" * 64
CURRENT_PHASE_IR_I1_BYTES = (
    b"# MRIE Current Phase\n\n**Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n"
)
CURRENT_PHASE_IR_R1_BYTES = (
    b"# MRIE Current Phase\n\n"
    b"**Active checkpoint:** `IR-R1 \xe2\x80\x94 Governed Incremental Refresh Live Retrieval`.\n"
)


def _namespace_snapshot(path: Path) -> tuple[tuple[str, str, bytes], ...]:
    if not path.exists():
        return ((".", "ABSENT", b""),)
    entries: list[tuple[str, str, bytes]] = [(".", "DIRECTORY", b"")]
    for entry in sorted(path.rglob("*"), key=lambda item: item.as_posix()):
        relative = entry.relative_to(path).as_posix()
        if entry.is_dir():
            entries.append((relative, "DIRECTORY", b""))
        else:
            entries.append((relative, "FILE", entry.read_bytes()))
    return tuple(entries)


def _synthetic_dependency_runtime(
    root: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> incremental_run_module._IRR1DependencyRuntimeAttestation:
    files = {
        ".venv/Scripts/python.exe": b"synthetic-python-executable",
        ".venv/pyvenv.cfg": b"home = synthetic\n",
        ".venv/Lib/site-packages/example/__init__.py": b"VALUE = 'verified'\n",
    }
    for relative, payload in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    monkeypatch.setattr(
        sys,
        "executable",
        str(root / ".venv/Scripts/python.exe"),
    )
    return incremental_run_module._attest_ir_r1_dependency_runtime(root)


@pytest.mark.parametrize("baseline_only", [False, True])
def test_stale_precontact_invocation_leaves_raw_and_inventory_namespaces_unchanged(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    baseline_only: bool,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    synthetic_permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    if baseline_only:
        (raw_path / "admitted-baseline").mkdir(parents=True)
        (raw_path / "admitted-baseline/evidence.bin").write_bytes(b"baseline-raw")
        inventory_path.mkdir(parents=True)
        (inventory_path / "000001.json").write_bytes(b"baseline-inventory")
        (inventory_path / "active.json").write_bytes(b"baseline-active")
    before = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    active_inventory = cast(PublishedRawInventorySet, object()) if baseline_only else None
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: active_inventory,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        lambda *_args, **_kwargs: pytest.fail(
            "stale pre-contact invocation reached parent loading"
        ),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="latest completed XNYS"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: datetime(2026, 9, 9, 12, 0, tzinfo=UTC),
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            client_factory=lambda _ledger: pytest.fail(
                "stale pre-contact invocation constructed a client"
            ),
            synthetic_execution_permit=synthetic_permit,
        )

    after = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    assert after == before


def test_stale_plan_only_continuation_is_refused_without_namespace_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    synthetic_permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    ImmutableManifestStore(root, raw_path / "manifests").publish(authority.plan)
    ledger_path = raw_path / "attempt-ledgers" / RUN_ID
    before = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    constructed: list[bool] = []
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: None,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        lambda *_args, **_kwargs: pytest.fail(
            "stale plan-only continuation reached parent loading"
        ),
    )

    def client_factory(_ledger: ImmutableAttemptLedger) -> ScriptedLiveClient:
        constructed.append(True)
        raise AssertionError("stale plan-only continuation constructed a client")

    with pytest.raises(SourceAccessNotAuthorizedError, match="latest completed XNYS"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: datetime(2026, 9, 9, 12, 0, tzinfo=UTC),
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            client_factory=client_factory,
            synthetic_execution_permit=synthetic_permit,
        )

    after = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    assert after == before
    assert not ledger_path.exists()
    assert constructed == []


@pytest.mark.parametrize(
    ("authenticated_baseline", "expected_error", "message"),
    [
        (
            False,
            ImmutableWriteError,
            "current-run evidence exists without its active baseline",
        ),
        (True, SourceAccessNotAuthorizedError, "latest completed XNYS"),
    ],
    ids=["missing-active-baseline", "stale-authenticated-baseline"],
)
def test_pending_no_contact_is_refused_before_reconciliation_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    authenticated_baseline: bool,
    expected_error: type[Exception],
    message: str,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    synthetic_permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    ImmutableManifestStore(root, raw_path / "manifests").publish(authority.plan)
    ledger_path = raw_path / "attempt-ledgers" / RUN_ID
    ledger = ImmutableAttemptLedger(
        root,
        ledger_path,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    endpoint_identity = endpoint_identity_for("XLK")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity,
        started_at=NOW,
    )
    egress = ledger.reserve_egress(
        adapter,
        endpoint_identity,
        NOW + timedelta(microseconds=1),
    )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=NOW + timedelta(microseconds=2),
    )
    before_recovery = ledger.recovery_state()
    assert before_recovery.kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    before = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    constructed: list[bool] = []
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: None,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        lambda *_args, **_kwargs: SimpleNamespace(),
    )
    if authenticated_baseline:
        monkeypatch.setattr(
            incremental_run_module,
            "_authenticate_ir_r1_existing_activation",
            lambda *_args, **_kwargs: cast(Any, object()),
        )

    def client_factory(_ledger: ImmutableAttemptLedger) -> ScriptedLiveClient:
        constructed.append(True)
        raise AssertionError("stale pending NO_CONTACT constructed a client")

    with pytest.raises(expected_error, match=message):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: datetime(2026, 9, 9, 12, 0, tzinfo=UTC),
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            client_factory=client_factory,
            synthetic_execution_permit=synthetic_permit,
        )

    after = (_namespace_snapshot(raw_path), _namespace_snapshot(inventory_path))
    assert after == before
    assert ledger.recovery_state() == before_recovery
    assert not list((ledger_path / "adapter/outcomes").glob("*.json"))
    assert not (ledger_path / "summary.json").exists()
    assert constructed == []


def test_legacy_noop_runtime_guard_cannot_authorize_execution() -> None:
    with pytest.raises(TypeError, match="source_runtime_guard"):
        cast(Any, incremental_run_module.execute_frozen_ir_r1)(
            cast(Settings, object()),
            _validated_authority(),
            **{"source_runtime_guard": lambda: None},
        )


def test_production_root_rejects_injected_client_before_construction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    constructed: list[bool] = []
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: AUTHORIZED_ROOT,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        lambda *_args, **_kwargs: pytest.fail("production injection reached raw parent evidence"),
    )

    def injected_factory(_ledger: ImmutableAttemptLedger) -> ScriptedLiveClient:
        constructed.append(True)
        raise AssertionError("production injection constructed a client")

    with pytest.raises(SourceAccessNotAuthorizedError, match="prohibits injected clients"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: NOW,
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            client_factory=injected_factory,
        )

    assert constructed == []


def test_production_root_rejects_foreign_source_runtime_permit_before_transport(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    frozen = authority.authority
    foreign_permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=frozen.run_id,
        authority_sha256=authority.content_sha256,
        launcher_sha256=frozen.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_schema_version=frozen.dependency_runtime_schema_version,
        python_executable_sha256=frozen.python_executable_sha256,
        dependency_runtime_inventory_sha256=(frozen.dependency_runtime_inventory_sha256),
        python_runtime_identity_sha256=frozen.python_runtime_identity_sha256,
        finder=object(),
        _seal=object(),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: AUTHORIZED_ROOT,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        lambda *_args, **_kwargs: pytest.fail(
            "foreign source-runtime permit reached raw parent evidence"
        ),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="exact source-runtime permit"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: NOW,
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            source_runtime_permit=foreign_permit,
        )


def test_source_runtime_permit_rejects_dependency_hash_outside_authority() -> None:
    authority = _validated_authority()
    frozen = authority.authority
    mismatched_permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=frozen.run_id,
        authority_sha256=authority.content_sha256,
        launcher_sha256=frozen.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_schema_version=frozen.dependency_runtime_schema_version,
        python_executable_sha256=frozen.python_executable_sha256,
        dependency_runtime_inventory_sha256="0" * 64,
        python_runtime_identity_sha256=frozen.python_runtime_identity_sha256,
        finder=object(),
        _seal=incremental_run_module._SOURCE_RUNTIME_PERMIT_SEAL,
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="exact source-runtime permit"):
        incremental_run_module._validate_ir_r1_source_runtime_permit(
            authority,
            mismatched_permit,
        )


def test_runtime_validated_client_rechecks_immediately_before_fetch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[str] = []

    class BoundaryClient:
        @property
        def mode(self) -> SourceClientMode:
            return SourceClientMode.LIVE

        def fetch_governed(
            self,
            _request: HistoryRequest,
            _adapter_reservation: AdapterAttemptReservation,
        ) -> PendingHistoryLike:
            events.append("fetch-can-egress")
            return cast(PendingHistoryLike, object())

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_permit",
        lambda *_args, **_kwargs: events.append("runtime-revalidated"),
    )
    client = incremental_run_module._RuntimeValidatedIRR1Client(
        client=BoundaryClient(),
        authority=_validated_authority(),
        permit=cast(incremental_run_module.IRR1SourceRuntimePermit, object()),
    )

    client.fetch_governed(
        cast(HistoryRequest, object()),
        cast(AdapterAttemptReservation, object()),
    )

    assert events == ["runtime-revalidated", "fetch-can-egress"]


def test_retained_dependency_identity_never_calls_full_scanner_across_57_fetches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = 0

    def lightweight() -> tuple[str, str, str, str, int]:
        nonlocal calls
        calls += 1
        return (
            incremental_run_module.IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            DEPENDENCY_RUNTIME_SHA256,
            PYTHON_EXECUTABLE_SHA256,
            PYTHON_RUNTIME_SHA256,
            1,
        )

    finder = SimpleNamespace(
        mrie_validate_dependency_runtime=lightweight,
        mrie_validate_runtime_closure=lambda: RUNTIME_CLOSURE_IDENTITY,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_attest_ir_r1_dependency_runtime",
        lambda _root: pytest.fail("per-fetch validation invoked the full scanner"),
    )

    for _attempt in range(57):
        observed = incremental_run_module._retained_ir_r1_dependency_identity(
            finder,
            schema_version=incremental_run_module.IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
            python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
            python_identity_sha256=PYTHON_RUNTIME_SHA256,
        )
        assert observed[-1] == 1

    assert calls == 57


@pytest.mark.parametrize(
    ("path", "message"),
    [
        ("mrie/runtime.py", "inventory is invalid"),
        ("src/mrie/runtime.pyc", "inventory is invalid"),
        (r"src\mrie\runtime.py", "inventory is invalid"),
        ("src/mrie//runtime.py", "inventory is invalid"),
        ("src/mrie/../runtime.py", "inventory is invalid"),
        ("src/mrie/bad-name.py", "module identity is invalid"),
        ("src/mrie/.py", "module identity is invalid"),
    ],
)
def test_source_runtime_module_name_rejects_noncanonical_or_unimportable_paths(
    path: str,
    message: str,
) -> None:
    with pytest.raises(SourceAccessNotAuthorizedError, match=message):
        incremental_run_module._module_name_for_source_path(path)

    assert incremental_run_module._module_name_for_source_path("src/mrie/__init__.py") == "mrie"
    assert (
        incremental_run_module._module_name_for_source_path("src/mrie/pkg/__init__.py")
        == "mrie.pkg"
    )
    assert incremental_run_module._module_name_for_source_path("src/mrie/pkg/runtime.py") == (
        "mrie.pkg.runtime"
    )


@pytest.mark.parametrize(
    "finder",
    [
        object(),
        SimpleNamespace(mrie_validate_dependency_runtime=None),
        SimpleNamespace(mrie_validate_dependency_runtime=lambda: ("changed",)),
    ],
    ids=["validator-absent", "validator-not-callable", "identity-changed"],
)
def test_retained_dependency_identity_rejects_absent_or_changed_validator(finder: object) -> None:
    message = (
        "validator is absent"
        if not callable(getattr(finder, "mrie_validate_dependency_runtime", None))
        else "changed after attestation"
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match=message):
        incremental_run_module._retained_ir_r1_dependency_identity(
            finder,
            schema_version=incremental_run_module.IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
            inventory_sha256=DEPENDENCY_RUNTIME_SHA256,
            python_executable_sha256=PYTHON_EXECUTABLE_SHA256,
            python_identity_sha256=PYTHON_RUNTIME_SHA256,
        )


@pytest.mark.parametrize(
    "closure_validator",
    [None, "not-callable", lambda: ("changed",)],
    ids=["absent", "not-callable", "identity-changed"],
)
def test_retained_dependency_identity_requires_finalized_runtime_closure(
    closure_validator: object,
) -> None:
    retained_identity = (
        incremental_run_module.IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
        DEPENDENCY_RUNTIME_SHA256,
        PYTHON_EXECUTABLE_SHA256,
        PYTHON_RUNTIME_SHA256,
        1,
    )
    finder = SimpleNamespace(
        mrie_validate_dependency_runtime=lambda: retained_identity,
        mrie_validate_runtime_closure=closure_validator,
    )
    with pytest.raises(
        SourceAccessNotAuthorizedError,
        match="finalized IR-R1 runtime closure is absent or changed",
    ):
        incremental_run_module._retained_ir_r1_dependency_identity(
            finder,
            schema_version=retained_identity[0],
            inventory_sha256=retained_identity[1],
            python_executable_sha256=retained_identity[2],
            python_identity_sha256=retained_identity[3],
        )


@dataclass(slots=True)
class _SyntheticSourceRuntime:
    permit: incremental_run_module.IRR1SourceRuntimePermit
    finder: SimpleNamespace
    runtime_sys: SimpleNamespace
    inventory: tuple[tuple[str, int, str], ...]
    attestations: dict[str, tuple[str, str, str, str, str, str]]
    modules: dict[str, ModuleType]


def _synthetic_source_runtime(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> _SyntheticSourceRuntime:
    root = create_governed_root(tmp_path / "source-runtime")
    launcher_payload = b"# exact synthetic source-only launcher\n"
    launcher_sha256 = hashlib.sha256(launcher_payload).hexdigest().upper()
    source_payloads = (
        ("src/mrie/__init__.py", b"# synthetic package\n"),
        ("src/mrie/runtime.py", b"VALUE = 'synthetic'\n"),
    )
    inventory = tuple(
        (relative, len(payload), hashlib.sha256(payload).hexdigest().upper())
        for relative, payload in source_payloads
    )
    canonical_files = [
        {"path": relative, "byte_count": byte_count, "sha256": source_sha256}
        for relative, byte_count, source_sha256 in inventory
    ]
    inventory_sha256 = (
        hashlib.sha256(
            json.dumps(
                canonical_files,
                allow_nan=False,
                ensure_ascii=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
        )
        .hexdigest()
        .upper()
    )
    attestations: dict[str, tuple[str, str, str, str, str, str]] = {}
    modules: dict[str, ModuleType] = {}
    for relative, _byte_count, source_sha256 in inventory:
        module_name = incremental_run_module._module_name_for_source_path(relative)
        attestation = (
            incremental_run_module._IR_R1_SOURCE_RUNTIME_SCHEMA_VERSION,
            incremental_run_module.IR_R1_LAUNCHER_RELATIVE_PATH.as_posix(),
            launcher_sha256,
            inventory_sha256,
            relative,
            source_sha256,
        )
        attestations[module_name] = attestation
        loader = SimpleNamespace(mrie_source_only_attestation=attestation)
        source_path = root / relative
        module = ModuleType(module_name)
        module.__file__ = str(source_path)
        module.__spec__ = importlib.machinery.ModuleSpec(
            module_name,
            cast(Any, loader),
            origin=str(source_path),
        )
        modules[module_name] = module

    retained_identity = (
        incremental_run_module.IR_R1_DEPENDENCY_RUNTIME_SCHEMA_VERSION,
        DEPENDENCY_RUNTIME_SHA256,
        PYTHON_EXECUTABLE_SHA256,
        PYTHON_RUNTIME_SHA256,
        1,
    )
    finder = SimpleNamespace(
        mrie_validate_dependency_runtime=lambda: retained_identity,
        mrie_validate_runtime_closure=lambda: RUNTIME_CLOSURE_IDENTITY,
        mrie_dependency_runtime_schema_version=retained_identity[0],
        mrie_dependency_runtime_inventory_sha256=retained_identity[1],
        mrie_python_executable_sha256=retained_identity[2],
        mrie_python_runtime_identity_sha256=retained_identity[3],
        mrie_source_only_schema_version=(
            incremental_run_module._IR_R1_SOURCE_RUNTIME_SCHEMA_VERSION
        ),
        mrie_source_only_launcher_sha256=launcher_sha256,
        mrie_bootstrap_attestation_sha256="",
        mrie_source_only_inventory_sha256=inventory_sha256,
        mrie_source_only_inventory=inventory,
        mrie_source_only_attestations=attestations,
    )
    launcher = ModuleType("__main__")
    launcher_path = root / incremental_run_module.IR_R1_LAUNCHER_RELATIVE_PATH
    launcher.__file__ = str(launcher_path)
    vars(launcher)["__launcher_byte_count__"] = len(launcher_payload)
    vars(launcher)["__launcher_stdin_sha256__"] = launcher_sha256
    active_argv = ["-c", "--mode", "RUN"]
    original_argv = [
        r"C:\Python312\python.exe",
        "-I",
        "-S",
        "-B",
        "-P",
        "-c",
        incremental_run_module._IR_R1_IN_MEMORY_BOOTSTRAP,
        str(launcher_path),
        "--mode",
        "RUN",
    ]
    python_executable = root / incremental_run_module.IR_R1_PYTHON_EXECUTABLE_RELATIVE_PATH
    profile_sha256 = incremental_run_module._ir_r1_bootstrap_profile_sha256(
        python_executable=python_executable,
        launcher_path=launcher_path,
        working_directory=root,
        process_arguments=subprocess.list2cmdline(tuple(original_argv[1:])),
    )
    environment_snapshot = tuple(
        sorted(
            (
                (
                    incremental_run_module._IR_R1_BOOTSTRAP_PROFILE_ENV,
                    profile_sha256,
                ),
                ("SystemRoot", r"C:\Windows"),
                ("WINDIR", r"C:\Windows"),
            ),
            key=lambda item: item[0].casefold(),
        )
    )
    vars(launcher)["__mrie_ir_r1_stage_zero__"] = (
        incremental_run_module._IR_R1_BOOTSTRAP_ATTESTATION_SCHEMA,
        tuple(original_argv),
        ("-c", str(launcher_path), *active_argv[1:]),
        (1, 1, 1, True),
        profile_sha256,
        environment_snapshot,
        str(root),
        str(launcher_path),
        len(launcher_payload),
        launcher_sha256,
    )
    profile_environment = {name.casefold(): value for name, value in environment_snapshot}
    post_pop_environment = {
        "systemroot": r"C:\Windows",
        "windir": r"C:\Windows",
    }
    bootstrap_attestation_sha256 = incremental_run_module._ir_r1_bootstrap_attestation_sha256(
        active_argv=tuple(active_argv),
        base_executable=original_argv[0],
        entry_argv=("-c", str(launcher_path), *active_argv[1:]),
        flags=(1, 1, 1, True),
        launcher_byte_count=len(launcher_payload),
        launcher_path=launcher_path,
        launcher_sha256=launcher_sha256,
        original_argv=tuple(original_argv),
        post_pop_environment=post_pop_environment,
        profile_environment=profile_environment,
        profile_sha256=profile_sha256,
        python_executable=python_executable,
        working_directory=root,
    )
    finder.mrie_bootstrap_attestation_sha256 = bootstrap_attestation_sha256
    vars(launcher)["__mrie_ir_r1_bootstrap_attestation_sha256__"] = bootstrap_attestation_sha256
    runtime_sys = SimpleNamespace(
        argv=active_argv,
        orig_argv=original_argv,
        _base_executable=original_argv[0],
        executable=str(python_executable),
        flags=SimpleNamespace(
            isolated=1,
            no_site=1,
            dont_write_bytecode=1,
            safe_path=True,
        ),
        meta_path=[finder],
        modules={"__main__": launcher, **modules},
    )

    def read_launcher(path: Path, observed_root: Path, *, required: bool = True) -> bytes:
        assert required
        assert path == root / incremental_run_module.IR_R1_LAUNCHER_RELATIVE_PATH
        assert observed_root == root
        return launcher_payload

    monkeypatch.setattr(incremental_run_module, "AUTHORIZED_ROOT", root)
    monkeypatch.setattr(incremental_run_module, "sys", runtime_sys)
    monkeypatch.setattr(cast(Any, incremental_run_module).os, "getcwd", lambda: str(root))
    monkeypatch.setattr(
        cast(Any, incremental_run_module).os,
        "environ",
        {"SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows"},
    )
    monkeypatch.setattr(incremental_run_module, "safe_read_bytes", read_launcher)
    monkeypatch.setattr(incremental_run_module, "_require_ir_r1_isolated_interpreter", lambda: None)
    permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=RUN_ID,
        authority_sha256="A" * 64,
        launcher_sha256=launcher_sha256,
        bootstrap_attestation_sha256=bootstrap_attestation_sha256,
        inventory_sha256=inventory_sha256,
        dependency_runtime_schema_version=retained_identity[0],
        python_executable_sha256=retained_identity[2],
        dependency_runtime_inventory_sha256=retained_identity[1],
        python_runtime_identity_sha256=retained_identity[3],
        finder=finder,
        _seal=incremental_run_module._SOURCE_RUNTIME_PERMIT_SEAL,
    )
    return _SyntheticSourceRuntime(
        permit=permit,
        finder=finder,
        runtime_sys=runtime_sys,
        inventory=inventory,
        attestations=attestations,
        modules=modules,
    )


def test_source_runtime_environment_accepts_exact_synthetic_attestation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime = _synthetic_source_runtime(tmp_path, monkeypatch)

    incremental_run_module._validate_ir_r1_source_runtime_environment(
        runtime.permit,
        required_modules=("mrie", "mrie.runtime"),
    )


@pytest.mark.parametrize(
    "mutation",
    [
        "cwd",
        "environment",
        "argv",
        "orig-argv",
        "coherent-vectors",
        "executable",
        "main",
        "finder",
        "digest",
    ],
)
def test_runtime_client_rejects_process_drift_at_last_pre_egress_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mutation: str,
) -> None:
    runtime = _synthetic_source_runtime(tmp_path, monkeypatch)
    fetched: list[bool] = []

    class BoundaryClient:
        @property
        def mode(self) -> SourceClientMode:
            return SourceClientMode.LIVE

        def fetch_governed(
            self,
            _request: HistoryRequest,
            _adapter_reservation: AdapterAttemptReservation,
        ) -> PendingHistoryLike:
            fetched.append(True)
            return cast(PendingHistoryLike, object())

    def validate_at_boundary(
        _authority: object,
        _permit: object,
        *,
        required_modules: tuple[str, ...],
    ) -> None:
        assert "mrie.sources.yfinance_live" in required_modules
        incremental_run_module._validate_ir_r1_source_runtime_environment(
            runtime.permit,
            required_modules=("mrie", "mrie.runtime"),
        )

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_permit",
        validate_at_boundary,
    )
    client = incremental_run_module._RuntimeValidatedIRR1Client(
        client=cast(GovernedIncrementalHistoryClient[PendingHistoryLike], BoundaryClient()),
        authority=cast(ValidatedIRR1Authority, object()),
        permit=runtime.permit,
    )
    if mutation == "cwd":
        monkeypatch.setattr(
            cast(Any, incremental_run_module).os,
            "getcwd",
            lambda: r"C:\foreign",
        )
    elif mutation == "environment":
        cast(Any, incremental_run_module).os.environ["PATH"] = r"C:\foreign"
    elif mutation == "argv":
        runtime.runtime_sys.argv.append("--foreign")
    elif mutation == "orig-argv":
        runtime.runtime_sys.orig_argv.append("--foreign")
    elif mutation == "coherent-vectors":
        runtime.runtime_sys.argv.append("--foreign")
        runtime.runtime_sys.orig_argv.append("--foreign")
        main_namespace = vars(runtime.runtime_sys.modules["__main__"])
        stage_zero = main_namespace["__mrie_ir_r1_stage_zero__"]
        changed_profile_sha256 = incremental_run_module._ir_r1_bootstrap_profile_sha256(
            python_executable=Path(runtime.runtime_sys.executable),
            launcher_path=Path(main_namespace["__file__"]),
            working_directory=cast(Any, incremental_run_module).AUTHORIZED_ROOT,
            process_arguments=subprocess.list2cmdline(tuple(runtime.runtime_sys.orig_argv[1:])),
        )
        changed_environment = tuple(
            (
                name,
                changed_profile_sha256
                if name.casefold() == incremental_run_module._IR_R1_BOOTSTRAP_PROFILE_ENV.casefold()
                else value,
            )
            for name, value in stage_zero[5]
        )
        main_namespace["__mrie_ir_r1_stage_zero__"] = (
            stage_zero[0],
            tuple(runtime.runtime_sys.orig_argv),
            (
                "-c",
                main_namespace["__file__"],
                *runtime.runtime_sys.argv[1:],
            ),
            stage_zero[3],
            changed_profile_sha256,
            changed_environment,
            *stage_zero[6:],
        )
    elif mutation == "executable":
        runtime.runtime_sys.executable = r"C:\foreign\python.exe"
    elif mutation == "main":
        runtime.runtime_sys.modules["__main__"] = ModuleType("__main__")
    elif mutation == "finder":
        runtime.runtime_sys.meta_path[0] = object()
    else:
        vars(runtime.runtime_sys.modules["__main__"])[
            "__mrie_ir_r1_bootstrap_attestation_sha256__"
        ] = "0" * 64

    with pytest.raises(SourceAccessNotAuthorizedError):
        client.fetch_governed(
            cast(HistoryRequest, object()),
            cast(AdapterAttemptReservation, object()),
        )

    assert fetched == []


@pytest.mark.parametrize(
    ("corruption", "message"),
    [
        ("displaced-finder", "source-only finder was displaced"),
        ("dependency-identity", "dependency runtime changed"),
        ("finder-identity", "finder identity changed"),
        ("bootstrap-finder-identity", "finder identity changed"),
        ("inventory-list", "inventory is absent"),
        ("attestations-absent", "inventory is absent"),
        ("malformed-entry", "inventory is invalid"),
        ("malformed-fields", "inventory is invalid"),
        ("ambiguous-entry", "inventory is ambiguous"),
        ("changed-attestation", "module inventory attestation changed"),
        ("unsorted-inventory", "inventory is not canonical"),
        ("changed-inventory-hash", "inventory hash changed"),
        ("launcher-absent", "launcher runtime is absent"),
        ("launcher-identity", "bootstrap attestation changed"),
        ("bootstrap-main-digest", "launcher identity changed"),
        ("bootstrap-original-argv", "bootstrap attestation changed"),
        ("bootstrap-active-argv", "bootstrap attestation changed"),
        ("bootstrap-main-globals", "bootstrap attestation changed"),
        ("bootstrap-environment", "bootstrap attestation changed"),
        ("bootstrap-marker-reseeded", "bootstrap attestation changed"),
        ("bootstrap-live-cwd", "bootstrap attestation changed"),
        ("bootstrap-live-environment", "bootstrap attestation changed"),
        ("bootstrap-live-executable", "bootstrap attestation changed"),
        ("invalid-loaded-module", "invalid runtime identity"),
        ("missing-module-origin", "lacks an exact source-only origin"),
        ("changed-module-attestation", "lacks exact source-only attestation"),
        ("required-module-absent", "required IR-R1 source-only module is absent"),
        ("finder-changed-during-validation", "finder changed during validation"),
    ],
)
def test_source_runtime_environment_rejects_each_attestation_boundary(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    corruption: str,
    message: str,
) -> None:
    runtime = _synthetic_source_runtime(tmp_path, monkeypatch)
    permit = runtime.permit
    required_modules: tuple[str, ...] = ("mrie", "mrie.runtime")

    if corruption == "displaced-finder":
        runtime.runtime_sys.meta_path = [object()]
    elif corruption == "dependency-identity":
        runtime.finder.mrie_python_executable_sha256 = "0" * 64
    elif corruption == "finder-identity":
        runtime.finder.mrie_source_only_launcher_sha256 = "0" * 64
    elif corruption == "bootstrap-finder-identity":
        runtime.finder.mrie_bootstrap_attestation_sha256 = "0" * 64
    elif corruption == "inventory-list":
        runtime.finder.mrie_source_only_inventory = list(runtime.inventory)
    elif corruption == "attestations-absent":
        runtime.finder.mrie_source_only_attestations = None
    elif corruption == "malformed-entry":
        runtime.finder.mrie_source_only_inventory = (cast(Any, ["not", "immutable"]),)
    elif corruption == "malformed-fields":
        runtime.finder.mrie_source_only_inventory = ((123, True, "not-a-sha256"),)
    elif corruption == "ambiguous-entry":
        runtime.finder.mrie_source_only_inventory = (
            runtime.inventory[0],
            runtime.inventory[0],
            runtime.inventory[1],
        )
    elif corruption == "changed-attestation":
        runtime.finder.mrie_source_only_attestations = {
            **runtime.attestations,
            "mrie": (*runtime.attestations["mrie"][:-1], "0" * 64),
        }
    elif corruption == "unsorted-inventory":
        runtime.finder.mrie_source_only_inventory = tuple(reversed(runtime.inventory))
    elif corruption == "changed-inventory-hash":
        changed_hash = "0" * 64
        permit = dataclass_replace(permit, inventory_sha256=changed_hash)
        runtime.finder.mrie_source_only_inventory_sha256 = changed_hash
        runtime.finder.mrie_source_only_attestations = {
            module_name: (*attestation[:3], changed_hash, *attestation[4:])
            for module_name, attestation in runtime.attestations.items()
        }
    elif corruption == "launcher-absent":
        runtime.runtime_sys.modules["__main__"] = object()
    elif corruption == "launcher-identity":
        vars(runtime.runtime_sys.modules["__main__"])["__launcher_byte_count__"] = -1
    elif corruption == "bootstrap-main-digest":
        vars(runtime.runtime_sys.modules["__main__"])[
            "__mrie_ir_r1_bootstrap_attestation_sha256__"
        ] = "0" * 64
    elif corruption == "bootstrap-original-argv":
        runtime.runtime_sys.orig_argv = [*runtime.runtime_sys.orig_argv, "--foreign"]
    elif corruption == "bootstrap-active-argv":
        runtime.runtime_sys.argv = [*runtime.runtime_sys.argv, "--foreign"]
    elif corruption == "bootstrap-main-globals":
        stage_zero = vars(runtime.runtime_sys.modules["__main__"])["__mrie_ir_r1_stage_zero__"]
        vars(runtime.runtime_sys.modules["__main__"])["__mrie_ir_r1_stage_zero__"] = (
            *stage_zero[:6],
            r"C:\foreign-root",
            *stage_zero[7:],
        )
    elif corruption == "bootstrap-environment":
        stage_zero = vars(runtime.runtime_sys.modules["__main__"])["__mrie_ir_r1_stage_zero__"]
        vars(runtime.runtime_sys.modules["__main__"])["__mrie_ir_r1_stage_zero__"] = (
            *stage_zero[:5],
            (("PATH", r"C:\foreign"),),
            *stage_zero[6:],
        )
    elif corruption == "bootstrap-marker-reseeded":
        monkeypatch.setenv(incremental_run_module._IR_R1_BOOTSTRAP_PROFILE_ENV, "0" * 64)
    elif corruption == "bootstrap-live-cwd":
        monkeypatch.setattr(
            cast(Any, incremental_run_module).os,
            "getcwd",
            lambda: r"C:\foreign-root",
        )
    elif corruption == "bootstrap-live-environment":
        cast(Any, incremental_run_module).os.environ["PATH"] = r"C:\foreign"
    elif corruption == "bootstrap-live-executable":
        runtime.runtime_sys.executable = r"C:\foreign\python.exe"
    elif corruption == "invalid-loaded-module":
        runtime.runtime_sys.modules["mrie"] = object()
    elif corruption == "missing-module-origin":
        runtime.modules["mrie"].__spec__ = None
    elif corruption == "changed-module-attestation":
        spec = runtime.modules["mrie"].__spec__
        assert spec is not None and spec.loader is not None
        vars(spec.loader)["mrie_source_only_attestation"] = object()
    elif corruption == "required-module-absent":
        required_modules = (*required_modules, "mrie.absent")
    elif corruption == "finder-changed-during-validation":

        def displacing_validator() -> tuple[str, str, str, str, int]:
            runtime.runtime_sys.meta_path = [object()]
            return (
                permit.dependency_runtime_schema_version,
                permit.dependency_runtime_inventory_sha256,
                permit.python_executable_sha256,
                permit.python_runtime_identity_sha256,
                1,
            )

        runtime.finder.mrie_validate_dependency_runtime = displacing_validator
    else:
        raise AssertionError(f"Unhandled corruption: {corruption}")

    with pytest.raises(SourceAccessNotAuthorizedError, match=message):
        incremental_run_module._validate_ir_r1_source_runtime_environment(
            permit,
            required_modules=required_modules,
        )


@pytest.mark.parametrize(
    "corruption",
    ["not-isolated", "site-enabled", "bytecode-enabled", "unsafe-path", "sitecustomize"],
)
def test_isolated_interpreter_gate_rejects_each_runtime_escape(
    monkeypatch: pytest.MonkeyPatch,
    corruption: str,
) -> None:
    flags = SimpleNamespace(isolated=1, no_site=1, dont_write_bytecode=1, safe_path=True)
    modules: dict[str, object] = {}
    if corruption == "not-isolated":
        flags.isolated = 0
    elif corruption == "site-enabled":
        flags.no_site = 0
    elif corruption == "bytecode-enabled":
        flags.dont_write_bytecode = 0
    elif corruption == "unsafe-path":
        flags.safe_path = False
    elif corruption == "sitecustomize":
        modules["sitecustomize"] = object()
    monkeypatch.setattr(
        incremental_run_module,
        "sys",
        SimpleNamespace(flags=flags, modules=modules),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="exact isolated"):
        incremental_run_module._require_ir_r1_isolated_interpreter()


def test_source_runtime_permit_issue_and_validation_bind_every_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    frozen = authority.authority
    finder = SimpleNamespace(mrie_bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256)
    validations: list[tuple[incremental_run_module.IRR1SourceRuntimePermit, tuple[str, ...]]] = []
    monkeypatch.setattr(incremental_run_module, "sys", SimpleNamespace(meta_path=[finder]))
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_environment",
        lambda permit, *, required_modules: validations.append((permit, required_modules)),
    )

    permit = incremental_run_module._issue_ir_r1_source_runtime_permit(
        authority,
        launcher_sha256=frozen.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_inventory_sha256=frozen.dependency_runtime_inventory_sha256,
        python_executable_sha256=frozen.python_executable_sha256,
        python_runtime_identity_sha256=frozen.python_runtime_identity_sha256,
    )

    assert permit.finder is finder
    assert validations == [(permit, incremental_run_module._IR_R1_REQUIRED_SOURCE_MODULES)]
    validations.clear()
    incremental_run_module._validate_ir_r1_source_runtime_permit(
        authority,
        permit,
        required_modules=("mrie",),
    )
    assert validations == [(permit, ("mrie",))]


@pytest.mark.parametrize(
    "corruption",
    [
        "launcher",
        "bootstrap",
        "inventory",
        "dependency-inventory",
        "python-executable",
        "python-identity",
        "finder-absent",
    ],
)
def test_source_runtime_permit_issue_rejects_unbound_identity(
    monkeypatch: pytest.MonkeyPatch,
    corruption: str,
) -> None:
    authority = _validated_authority()
    frozen = authority.authority
    values = {
        "launcher_sha256": frozen.launcher_sha256,
        "bootstrap_attestation_sha256": BOOTSTRAP_ATTESTATION_SHA256,
        "inventory_sha256": "A" * 64,
        "dependency_runtime_inventory_sha256": frozen.dependency_runtime_inventory_sha256,
        "python_executable_sha256": frozen.python_executable_sha256,
        "python_runtime_identity_sha256": frozen.python_runtime_identity_sha256,
    }
    if corruption == "launcher":
        values["launcher_sha256"] = "0" * 64
    elif corruption == "bootstrap":
        values["bootstrap_attestation_sha256"] = "invalid"
    elif corruption == "inventory":
        values["inventory_sha256"] = "invalid"
    elif corruption == "dependency-inventory":
        values["dependency_runtime_inventory_sha256"] = "0" * 64
    elif corruption == "python-executable":
        values["python_executable_sha256"] = "0" * 64
    elif corruption == "python-identity":
        values["python_runtime_identity_sha256"] = "0" * 64
    finder = SimpleNamespace(mrie_bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256)
    monkeypatch.setattr(
        incremental_run_module,
        "sys",
        SimpleNamespace(meta_path=[] if corruption == "finder-absent" else [finder]),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_environment",
        lambda *_args, **_kwargs: pytest.fail("invalid permit request reached validation"),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="permit request is invalid"):
        incremental_run_module._issue_ir_r1_source_runtime_permit(
            authority,
            **values,
        )


@pytest.mark.parametrize(
    "corruption",
    [
        "missing",
        "wrong-type",
        "seal",
        "run-id",
        "authority",
        "launcher",
        "bootstrap",
        "inventory",
        "schema",
        "python-executable",
        "python-identity",
    ],
)
def test_source_runtime_permit_validation_rejects_each_foreign_binding(
    monkeypatch: pytest.MonkeyPatch,
    corruption: str,
) -> None:
    authority = _validated_authority()
    frozen = authority.authority
    valid_permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=frozen.run_id,
        authority_sha256=authority.content_sha256,
        launcher_sha256=frozen.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_schema_version=frozen.dependency_runtime_schema_version,
        python_executable_sha256=frozen.python_executable_sha256,
        dependency_runtime_inventory_sha256=frozen.dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=frozen.python_runtime_identity_sha256,
        finder=object(),
        _seal=incremental_run_module._SOURCE_RUNTIME_PERMIT_SEAL,
    )
    permit: incremental_run_module.IRR1SourceRuntimePermit | None = valid_permit
    if corruption == "missing":
        permit = None
    elif corruption == "wrong-type":
        permit = cast(incremental_run_module.IRR1SourceRuntimePermit, object())
    elif corruption == "seal":
        permit = dataclass_replace(valid_permit, _seal=object())
    elif corruption == "run-id":
        permit = dataclass_replace(valid_permit, run_id="foreign-run")
    elif corruption == "authority":
        permit = dataclass_replace(valid_permit, authority_sha256="0" * 64)
    elif corruption == "launcher":
        permit = dataclass_replace(valid_permit, launcher_sha256="0" * 64)
    elif corruption == "bootstrap":
        permit = dataclass_replace(valid_permit, bootstrap_attestation_sha256="invalid")
    elif corruption == "inventory":
        permit = dataclass_replace(valid_permit, inventory_sha256="invalid")
    elif corruption == "schema":
        permit = dataclass_replace(valid_permit, dependency_runtime_schema_version="foreign-schema")
    elif corruption == "python-executable":
        permit = dataclass_replace(valid_permit, python_executable_sha256="0" * 64)
    elif corruption == "python-identity":
        permit = dataclass_replace(valid_permit, python_runtime_identity_sha256="0" * 64)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_environment",
        lambda *_args, **_kwargs: pytest.fail("foreign permit reached environment validation"),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="exact source-runtime permit"):
        incremental_run_module._validate_ir_r1_source_runtime_permit(authority, permit)


def _synthetic_adapter_reservation(
    authority: ValidatedIRR1Authority,
    request: HistoryRequest,
    *,
    ordinal: int,
) -> AdapterAttemptReservation:
    return AdapterAttemptReservation(
        reservation_id=f"adapter-attempt-synthetic-recovery-{ordinal:02d}",
        run_id=authority.authority.run_id,
        plan_sha256=authority.plan.content_sha256,
        symbol=request.symbol,
        logical_request_ordinal=ordinal,
        symbol_attempt_ordinal=1,
        adapter_attempt_ordinal=ordinal,
        endpoint_identity=endpoint_identity_for(request.symbol),
        reserved_at=NOW + timedelta(microseconds=ordinal),
    )


def _synthetic_request_manifest(
    authority: ValidatedIRR1Authority,
    request: HistoryRequest,
    *,
    requested_at: datetime,
) -> YFinanceRequestManifest:
    frozen = authority.authority
    return YFinanceRequestManifest(
        request_manifest_id=f"request-{frozen.run_id}-{request.symbol.casefold()}",
        run_id=frozen.run_id,
        symbol=request.symbol,
        start=request.start,
        end=request.end,
        read_timeout_seconds=frozen.read_timeout_seconds,
        max_response_bytes=frozen.max_response_bytes,
        max_attempts=frozen.max_adapter_attempts_per_symbol,
        max_requests_per_minute=frozen.max_requests_per_minute,
        safe_request_identity=endpoint_identity_for(request.symbol),
        requested_at=requested_at,
        created_at=requested_at,
    )


def test_precontact_recovery_skips_unreserved_and_unpublished_requests(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "precontact")
    read_paths: list[Path] = []
    empty_ledger = cast(
        ImmutableAttemptLedger,
        SimpleNamespace(verified_adapter_reservations=lambda: ()),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "safe_read_bytes",
        lambda path, _root, *, required=False: read_paths.append(path),
    )

    assert (
        incremental_run_module._recover_precontact_requests(
            root,
            authority=authority,
            ledger=empty_ledger,
        )
        == ()
    )
    assert read_paths == []

    first_request = authority.plan.requests[0]
    reservation = _synthetic_adapter_reservation(authority, first_request, ordinal=1)
    reserved_ledger = cast(
        ImmutableAttemptLedger,
        SimpleNamespace(verified_adapter_reservations=lambda: (reservation,)),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: pytest.fail("absent request reached manifest loading"),
    )

    assert (
        incremental_run_module._recover_precontact_requests(
            root,
            authority=authority,
            ledger=reserved_ledger,
        )
        == ()
    )
    assert len(read_paths) == 1


@pytest.mark.parametrize(
    ("corruption", "message"),
    [
        ("run-id", "pre-contact IR-R1 request changed"),
        ("requested-at", "pre-contact IR-R1 request changed"),
        ("created-at", "pre-contact IR-R1 request changed"),
    ],
)
def test_precontact_recovery_rejects_manifest_rebinding(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    corruption: str,
    message: str,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "precontact-rebinding")
    first_request = authority.plan.requests[0]
    reservation = _synthetic_adapter_reservation(authority, first_request, ordinal=1)
    ledger = cast(
        ImmutableAttemptLedger,
        SimpleNamespace(verified_adapter_reservations=lambda: (reservation,)),
    )
    publication = cast(Any, object())
    model = _synthetic_request_manifest(
        authority,
        first_request,
        requested_at=reservation.reserved_at,
    )
    if corruption == "run-id":
        model = model.model_copy(update={"run_id": "foreign-run"})
    elif corruption == "requested-at":
        model = model.model_copy(
            update={"requested_at": reservation.reserved_at + timedelta(microseconds=1)}
        )
    elif corruption == "created-at":
        model = model.model_copy(
            update={"created_at": reservation.reserved_at + timedelta(microseconds=1)}
        )
    monkeypatch.setattr(
        incremental_run_module,
        "safe_read_bytes",
        lambda *_args, **_kwargs: b"present",
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: (publication, model),
    )

    with pytest.raises(ImmutableWriteError, match=message):
        incremental_run_module._recover_precontact_requests(
            root,
            authority=authority,
            ledger=ledger,
        )


def test_precontact_recovery_accepts_exact_reserved_request(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "precontact-exact")
    first_request = authority.plan.requests[0]
    reservation = _synthetic_adapter_reservation(authority, first_request, ordinal=1)
    ledger = cast(
        ImmutableAttemptLedger,
        SimpleNamespace(verified_adapter_reservations=lambda: (reservation,)),
    )
    publication = cast(Any, object())
    model = _synthetic_request_manifest(
        authority,
        first_request,
        requested_at=reservation.reserved_at,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "safe_read_bytes",
        lambda *_args, **_kwargs: b"present",
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: (publication, model),
    )

    recovered = incremental_run_module._recover_precontact_requests(
        root,
        authority=authority,
        ledger=ledger,
    )

    assert recovered == ((first_request.symbol, publication),)


def _synthetic_sealed_recovery_ledger(
    authority: ValidatedIRR1Authority,
    *,
    outcome: AdapterOutcome,
) -> ImmutableAttemptLedger:
    attempts = tuple(
        SimpleNamespace(
            reservation=_synthetic_adapter_reservation(authority, request, ordinal=ordinal),
            outcome=SimpleNamespace(outcome=outcome),
            egress_disposition=None,
        )
        for ordinal, request in enumerate(authority.plan.requests, start=1)
    )
    published_summary = SimpleNamespace(
        summary=SimpleNamespace(
            complete=True,
            logical_request_count=len(CORE_UNIVERSE_SYMBOLS),
            per_symbol_adapter_counts=tuple(
                SimpleNamespace(symbol=symbol, adapter_attempt_count=1)
                for symbol in CORE_UNIVERSE_SYMBOLS
            ),
        )
    )
    return cast(
        ImmutableAttemptLedger,
        SimpleNamespace(
            summarize=lambda **_kwargs: published_summary,
            verify_summary=lambda *_args, **_kwargs: None,
            verified_adapter_attempts=lambda **_kwargs: attempts,
        ),
    )


def _install_synthetic_recovery_request_loader(
    monkeypatch: pytest.MonkeyPatch,
    authority: ValidatedIRR1Authority,
    *,
    corrupt_first: bool = False,
) -> None:
    by_identity = {
        f"request-{authority.authority.run_id}-{request.symbol.casefold()}": (
            request,
            _synthetic_request_manifest(authority, request, requested_at=NOW),
        )
        for request in authority.plan.requests
    }

    def load_request(*_args: object, **kwargs: object) -> tuple[object, YFinanceRequestManifest]:
        identity = cast(str, kwargs["identity"])
        request, model = by_identity[identity]
        if corrupt_first and request.symbol == CORE_UNIVERSE_SYMBOLS[0]:
            model = model.model_copy(update={"run_id": "foreign-run"})
        return object(), model

    monkeypatch.setattr(incremental_run_module, "_load_published_manifest", load_request)


@pytest.mark.parametrize(
    ("outcome", "source_present", "message"),
    [
        (AdapterOutcome.SUCCEEDED, False, "successful IR-R1 attempt has no source"),
        (AdapterOutcome.SUCCEEDED, True, "response has no exact CONTACTED evidence"),
        (
            AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
            False,
            "lifecycle lacks one success per symbol",
        ),
    ],
)
def test_sealed_live_response_recovery_fails_closed_on_incomplete_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    outcome: AdapterOutcome,
    source_present: bool,
    message: str,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "sealed-recovery")
    ledger = _synthetic_sealed_recovery_ledger(authority, outcome=outcome)
    _install_synthetic_recovery_request_loader(monkeypatch, authority)
    source_model = SimpleNamespace(status=SourceManifestStatus.COMPLETE)
    monkeypatch.setattr(
        incremental_run_module,
        "_load_response_source_for_attempt",
        lambda *_args, **_kwargs: (object(), source_model) if source_present else None,
    )

    with pytest.raises(ImmutableWriteError, match=message):
        incremental_run_module._recover_live_responses(
            root,
            authority=authority,
            sessions=(),
            ledger=ledger,
        )


def test_sealed_live_response_recovery_rejects_request_manifest_drift(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "sealed-request-drift")
    ledger = _synthetic_sealed_recovery_ledger(authority, outcome=AdapterOutcome.SUCCEEDED)
    _install_synthetic_recovery_request_loader(monkeypatch, authority, corrupt_first=True)

    with pytest.raises(ImmutableWriteError, match="request manifest changed"):
        incremental_run_module._recover_live_responses(
            root,
            authority=authority,
            sessions=(),
            ledger=ledger,
        )


def test_dependency_mutation_after_first_gate_refuses_before_raw_client_or_egress(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    monkeypatch.setattr(incremental_run_module, "AUTHORIZED_ROOT", root)
    dependency_runtime = _synthetic_dependency_runtime(root, monkeypatch)
    authority = _validated_authority(
        python_executable_sha256=dependency_runtime.python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime.inventory_sha256,
        python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
    )
    frozen = authority.authority

    def retained_guard_refuses() -> tuple[str, str, str, str, int]:
        raise SourceAccessNotAuthorizedError(
            "The verified IR-R1 dependency runtime changed after attestation."
        )

    finder = SimpleNamespace(
        mrie_dependency_runtime_schema_version=dependency_runtime.schema_version,
        mrie_python_executable_sha256=dependency_runtime.python_executable_sha256,
        mrie_dependency_runtime_inventory_sha256=dependency_runtime.inventory_sha256,
        mrie_python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
        mrie_dependency_runtime_inventory=dependency_runtime.inventory,
        mrie_validate_dependency_runtime=retained_guard_refuses,
    )
    permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=frozen.run_id,
        authority_sha256=authority.content_sha256,
        launcher_sha256=frozen.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_schema_version=dependency_runtime.schema_version,
        python_executable_sha256=dependency_runtime.python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime.inventory_sha256,
        python_runtime_identity_sha256=dependency_runtime.python_identity_sha256,
        finder=finder,
        _seal=incremental_run_module._SOURCE_RUNTIME_PERMIT_SEAL,
    )
    (root / ".venv/Lib/site-packages/example/__init__.py").write_bytes(b"VALUE = 'substituted'\n")
    constructed: list[bool] = []

    def forbidden_client(*_args: object, **_kwargs: object) -> object:
        constructed.append(True)
        raise AssertionError("dependency drift reached client construction")

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_require_ir_r1_isolated_interpreter",
        lambda: None,
    )
    monkeypatch.setattr(
        sys,
        "meta_path",
        [finder, *sys.meta_path],
    )
    monkeypatch.setattr(yfinance_live_module, "YFinanceLiveClient", forbidden_client)

    with pytest.raises(SourceAccessNotAuthorizedError, match="dependency runtime changed"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=lambda: NOW,
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            source_runtime_permit=permit,
        )

    assert not (root / "data/raw/yahoo").exists()
    assert constructed == []


def test_baseline_only_empty_recovery_revalidates_cutoff_before_contact() -> None:
    delayed_start = datetime(2026, 9, 9, 12, 0, tzinfo=UTC)

    with pytest.raises(SourceAccessNotAuthorizedError, match="latest completed XNYS"):
        incremental_run_module._validate_contact_capable_start(
            cutoff=CUTOFF,
            execution_started_at=delayed_start,
            recovery_kind=AttemptLedgerRecoveryKind.EMPTY,
        )


def test_delayed_proven_no_contact_revalidates_cutoff_before_retry() -> None:
    delayed_start = datetime(2026, 9, 9, 12, 0, tzinfo=UTC)

    with pytest.raises(SourceAccessNotAuthorizedError, match="latest completed XNYS"):
        incremental_run_module._validate_contact_capable_start(
            cutoff=CUTOFF,
            execution_started_at=delayed_start,
            recovery_kind=AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT,
        )


@pytest.mark.parametrize(
    "recovery_kind",
    [
        AttemptLedgerRecoveryKind.SEALED_COMPLETE,
        AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN,
        AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT,
    ],
)
def test_non_contact_recovery_state_cannot_reach_transport_freshness_gate(
    recovery_kind: AttemptLedgerRecoveryKind,
) -> None:
    with pytest.raises(SourceAccessNotAuthorizedError, match="non-contact recovery state"):
        incremental_run_module._validate_contact_capable_start(
            cutoff=CUTOFF,
            execution_started_at=NOW,
            recovery_kind=recovery_kind,
        )


@dataclass(slots=True)
class AdvancingClock:
    value: datetime = NOW

    def __call__(self) -> datetime:
        observed = self.value
        self.value += timedelta(microseconds=1)
        return observed


def _authority_model(
    *,
    json_output: bool = True,
    implementation_commit: str = IMPLEMENTATION_COMMIT,
    implementation_surface_sha256: str = "F" * 64,
    authorization_record_sha256: str = AUTHORIZATION_SHA256,
    review_record_sha256: str = REVIEW_SHA256,
    authorized_at: datetime = NOW - timedelta(hours=1),
    launcher_sha256: str = "1" * 64,
    python_executable_sha256: str = PYTHON_EXECUTABLE_SHA256,
    dependency_runtime_inventory_sha256: str = DEPENDENCY_RUNTIME_SHA256,
    python_runtime_identity_sha256: str = PYTHON_RUNTIME_SHA256,
    configuration_fingerprint: str = CONFIGURATION_SHA256,
    dependency_lock_sha256: str = LOCK_SHA256,
    current_phase_sha256: str = hashlib.sha256(CURRENT_PHASE_IR_R1_BYTES).hexdigest().upper(),
) -> FrozenIRR1Authority:
    sessions = xnys_sessions(date(2025, 1, 27), CUTOFF)
    request_end = CUTOFF + timedelta(days=1)
    from mrie.sources.incremental_acquisition import (
        IncrementalAcquisitionMode,
        build_incremental_plan,
    )

    plan = build_incremental_plan(
        run_id=RUN_ID,
        mode=IncrementalAcquisitionMode.RUN,
        start=date(2025, 1, 27),
        end=request_end,
    )
    command = incremental_run_module._exact_cli_command(
        launcher_sha256=launcher_sha256,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
        cutoff=CUTOFF,
        run_id=RUN_ID,
        destination=IR_R1_RAW_DESTINATION,
        json_output=json_output,
    )
    values: dict[str, object] = {
        "checkpoint_id": "IR-R1",
        "action_count": 1,
        "current_phase_sha256": current_phase_sha256,
        "command_identity": command,
        "launcher_relative_path": "scripts/ir_r1_run.py",
        "launcher_sha256": launcher_sha256,
        "source_import_policy": "EXACT_TRACKED_PY_SOURCE_ONLY",
        "dependency_runtime_schema_version": "mrie.ir_r1_dependency_runtime.v1",
        "python_executable_sha256": python_executable_sha256,
        "dependency_runtime_inventory_sha256": (dependency_runtime_inventory_sha256),
        "python_runtime_identity_sha256": python_runtime_identity_sha256,
        "configuration_fingerprint": configuration_fingerprint,
        "run_id": RUN_ID,
        "snapshot_id": f"snapshot-{RUN_ID}",
        "quality_manifest_id": f"quality-{RUN_ID}",
        "plan_sha256": plan.content_sha256,
        "mode": "RUN",
        "destination": IR_R1_RAW_DESTINATION,
        "inventory_destination": "data/manifests/raw-inventory",
        "provider_id": "yahoo_finance",
        "client_library": "yfinance",
        "client_version": "1.7.0",
        "source_mapping_version": "mrie.yfinance.v1",
        "source_schema_version": "yahoo.finance.chart.v8.raw_json",
        "history_basis": "LATEST_REVISED_HISTORY",
        "licensing_status": "UNKNOWN",
        "universe_version_id": "mrie.core19.v1",
        "universe_sha256": IR_R1_UNIVERSE_SHA256,
        "ordered_symbols": CORE_UNIVERSE_SYMBOLS,
        "first_session": date(2025, 1, 27),
        "cutoff": CUTOFF,
        "request_end": request_end,
        "xnys_session_count": len(sessions),
        "allowed_hosts": IR_R1_ALLOWED_HOSTS,
        "allowed_path_prefixes": IR_R1_ALLOWED_PATHS,
        "logical_request_count": 19,
        "max_adapter_attempts_per_symbol": 3,
        "max_adapter_attempts_total": 57,
        "max_http_egresses_total": 57,
        "authority_consumption_hook": IR_R1_AUTHORITY_HOOK,
        "read_timeout_seconds": 30.0,
        "max_response_bytes": 10_000_000,
        "max_requests_per_minute": 30,
        "retry_policy": IRR1RetryPolicy(
            base_backoff_seconds=0.0,
            max_backoff_seconds=10.0,
            jitter_seconds=0.0,
        ),
        "disk_cache_policy": "DISABLED_IN_MEMORY_NO_PATH",
        "parent_snapshot_id": ADMITTED_RAW_SNAPSHOT_ID,
        "parent_snapshot_manifest_sha256": IR_R1_PARENT_SNAPSHOT_SHA256,
        "parent_inventory_id": ADMITTED_RAW_BASELINE_ID,
        "parent_inventory_aggregate_sha256": ADMITTED_RAW_INVENTORY.aggregate_sha256,
        "request_manifest_ids": tuple(
            f"request-{RUN_ID}-{symbol.casefold()}" for symbol in CORE_UNIVERSE_SYMBOLS
        ),
    }
    return FrozenIRR1Authority.model_validate(
        {
            **values,
            "accepted_design_commit": IR_R1_ACCEPTED_DESIGN_COMMIT,
            "implementation_commit": implementation_commit,
            "implementation_surface_sha256": implementation_surface_sha256,
            "execution_scope_sha256": ir_r1_execution_scope_sha256(values),
            "authorization_record_sha256": authorization_record_sha256,
            "independent_review_record_sha256": review_record_sha256,
            "dependency_lock_sha256": dependency_lock_sha256,
            "authorized_at": authorized_at,
        }
    )


def _validated_authority(
    *,
    json_output: bool = True,
    python_executable_sha256: str = PYTHON_EXECUTABLE_SHA256,
    dependency_runtime_inventory_sha256: str = DEPENDENCY_RUNTIME_SHA256,
    python_runtime_identity_sha256: str = PYTHON_RUNTIME_SHA256,
) -> ValidatedIRR1Authority:
    model = _authority_model(
        json_output=json_output,
        python_executable_sha256=python_executable_sha256,
        dependency_runtime_inventory_sha256=dependency_runtime_inventory_sha256,
        python_runtime_identity_sha256=python_runtime_identity_sha256,
    )
    return validate_ir_r1_cli_authority(
        cutoff_text=CUTOFF.isoformat(),
        run_id=RUN_ID,
        destination=IR_R1_RAW_DESTINATION,
        json_output=json_output,
        now=NOW,
        authority_bytes=canonical_ir_r1_authority_bytes(model),
    )


def _synthetic_live_parent(
    root: Path,
    *,
    admitted_identity: bool = False,
) -> incremental_run_module.LiveParentEvidence:
    """Publish a complete isolated 400-session parent for production-shaped proof."""
    parent_run_id = "parent-ir-r1-offline-proof-20260904"
    parent_snapshot_id = (
        ADMITTED_RAW_SNAPSHOT_ID if admitted_identity else f"snapshot-{parent_run_id}"
    )
    clock = _DeterministicClock(NOW - timedelta(minutes=1))
    sessions = xnys_sessions(FROZEN_HISTORY_START, FROZEN_PARENT_CUTOFF)
    policy = IncrementalRehearsalPolicy(
        read_timeout_seconds=30.0,
        max_response_bytes=10_000_000,
        max_requests_per_minute=30,
        base_backoff_seconds=0.0,
        max_backoff_seconds=10.0,
        jitter_seconds=0.0,
    )
    plan = build_incremental_plan(
        run_id=parent_run_id,
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=FROZEN_PARENT_CUTOFF + timedelta(days=1),
    )
    destination = IncrementalRawDestination(
        root,
        run_id=parent_run_id,
        sessions=sessions,
        policy=policy,
        clock=clock,
        dependency_lock_sha256=LOCK_SHA256,
        configuration_fingerprint=CONFIGURATION_SHA256,
        command_identity="IR-R1 isolated synthetic parent proof",
    )
    publications: list[InstrumentPublication] = []
    for request in plan.requests:
        requested_at = clock()
        destination._publish_request(request, requested_at=requested_at)
        publication = destination.materialize(
            request,
            _synthetic_pending(request, sessions, clock),
            requested_at=requested_at,
            attempt_number=1,
        )
        destination._publications.append(publication)
        publications.append(publication)
    graph = destination.publish_initial_snapshot(
        tuple(publications),
        snapshot_id=parent_snapshot_id,
    )
    if admitted_identity:
        (destination.raw_path / ADMITTED_RAW_INVENTORY.attempt_marker_name).write_bytes(
            b'{"synthetic":"real-loader-parent"}\n'
        )
    entries, findings = inventory_raw_tree(root, destination.raw_path)
    assert findings == ()
    baseline = build_raw_vintage_inventory(
        inventory_id=(
            ADMITTED_RAW_BASELINE_ID if admitted_identity else f"raw-inventory-{parent_snapshot_id}"
        ),
        snapshot_id=parent_snapshot_id,
        snapshot_manifest_sha256=graph.snapshot_manifest.content_sha256,
        entries=raw_inventory_file_identities(entries),
    )
    return incremental_run_module.LiveParentEvidence(
        graph=graph,
        baseline_inventory=baseline,
        baseline_report=None,
    )


def _real_loader_authority(
    _monkeypatch: pytest.MonkeyPatch,
    _parent: incremental_run_module.LiveParentEvidence,
) -> ValidatedIRR1Authority:
    """Return frozen authority while the real loader uses an isolated active anchor."""
    return _validated_authority()


def _activate_real_loader_baseline(
    root: Path,
    parent: incremental_run_module.LiveParentEvidence,
    *,
    union_inventory_id: str = incremental_run_module.IR_R1_BASELINE_UNION_ID,
) -> None:
    """Publish the isolated baseline activation that precedes every RUN WIP state."""
    union = verification_module.build_raw_union_inventory(
        union_inventory_id=union_inventory_id,
        vintages=(parent.baseline_inventory,),
    )
    verification_module.publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=root / "data/raw/yahoo",
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(parent.baseline_inventory,),
        union=union,
    )


def _activate_foreign_two_vintage_union(
    root: Path,
    parent: incremental_run_module.LiveParentEvidence,
    *,
    current_plan: IncrementalAcquisitionPlan | None = None,
    foreign_ledger: bool = False,
) -> None:
    """Publish a structurally valid second vintage unrelated to current authority."""
    raw_path = root / "data/raw/yahoo"
    if current_plan is not None:
        ImmutableManifestStore(root, raw_path / "manifests").publish(current_plan)
    if foreign_ledger:
        assert current_plan is not None
        foreign_run_id = "foreign-active-ledger-20260904"
        ledger = ImmutableAttemptLedger(
            root,
            raw_path / "attempt-ledgers" / foreign_run_id,
            run_id=foreign_run_id,
            plan_sha256=current_plan.content_sha256,
        )
        request = current_plan.requests[0]
        ledger.reserve_adapter(
            symbol=request.symbol,
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for(request.symbol),
            started_at=NOW,
        )
    foreign_snapshot = parent.graph.snapshot_model.model_copy(
        update={
            "snapshot_id": "snapshot-foreign-active-child-20260904",
            "parent_snapshot_id": parent.graph.snapshot_model.snapshot_id,
            "run_id": "foreign-active-child-20260904",
        }
    )
    publication = ImmutableManifestStore(root, raw_path / "manifests").publish(foreign_snapshot)
    entries, findings = inventory_raw_tree(root, raw_path)
    assert findings == ()
    baseline_paths = {entry.relative_path for entry in parent.baseline_inventory.entries}
    foreign_entries = tuple(entry for entry in entries if entry.relative_path not in baseline_paths)
    assert publication.path.relative_to(root).as_posix() in {
        entry.relative_path for entry in foreign_entries
    }
    foreign_vintage = build_raw_vintage_inventory(
        inventory_id="raw-inventory-foreign-active-child-20260904",
        snapshot_id=foreign_snapshot.snapshot_id,
        snapshot_manifest_sha256=publication.content_sha256,
        entries=raw_inventory_file_identities(foreign_entries),
    )
    union = verification_module.build_raw_union_inventory(
        union_inventory_id="raw-union-foreign-active-child-20260904",
        vintages=(parent.baseline_inventory, foreign_vintage),
    )
    verification_module.publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw_path,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(parent.baseline_inventory, foreign_vintage),
        union=union,
    )


def test_exact_canonical_authority_is_accepted_and_noncanonical_bytes_are_rejected() -> None:
    authority = _authority_model()
    payload = canonical_ir_r1_authority_bytes(authority)

    validated = _validated_authority()

    assert validated.authority == authority
    assert validated.canonical_bytes == payload
    assert validated.content_sha256 == hashlib.sha256(payload).hexdigest().upper()
    with pytest.raises(SourceAccessNotAuthorizedError, match="not canonical"):
        validate_ir_r1_cli_authority(
            cutoff_text=CUTOFF.isoformat(),
            run_id=RUN_ID,
            destination=IR_R1_RAW_DESTINATION,
            json_output=True,
            now=NOW,
            authority_bytes=payload + b"\n",
        )


def test_absent_authority_refuses_before_dependency_or_raw_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    root.mkdir()
    dependency_scans: list[Path] = []
    raw_inspections: list[bool] = []

    def authority_absent(_path: Path, _root: Path) -> bytes:
        raise SourceAccessNotAuthorizedError(
            "RUN is not authorized: the frozen IR-R1 runtime authority artifact is absent."
        )

    monkeypatch.setattr(incremental_run_module, "AUTHORIZED_ROOT", root)
    monkeypatch.setattr(
        incremental_run_module,
        "_read_authority_candidate",
        authority_absent,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_attest_ir_r1_dependency_runtime",
        lambda observed_root: dependency_scans.append(observed_root),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: raw_inspections.append(True),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="authority artifact is absent"):
        validate_ir_r1_cli_authority(
            cutoff_text=CUTOFF.isoformat(),
            run_id=RUN_ID,
            destination=IR_R1_RAW_DESTINATION,
            json_output=True,
            now=NOW,
        )

    assert dependency_scans == []
    assert raw_inspections == []
    assert not (root / "data/raw/yahoo").exists()


def _git(root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return completed.stdout.strip()


def _tracked_governance_root(
    tmp_path: Path,
    *,
    commit_governance: bool = True,
    ignore_governance: bool = False,
    mismatched_review_scope: bool = False,
    mismatched_launcher_hash: bool = False,
    configuration_fingerprint: str = CONFIGURATION_SHA256,
    dependency_lock_sha256: str = LOCK_SHA256,
    current_phase_bytes: bytes = CURRENT_PHASE_IR_R1_BYTES,
) -> tuple[Path, FrozenIRR1Authority, bytes, str]:
    root = create_governed_root(tmp_path / "tracked-governance")
    (root / "requirements.lock").write_bytes(b"locked offline test\n")
    (root / "src").mkdir()
    (root / "src/runtime.py").write_bytes(b"VALUE = 'reviewed'\n")
    (root / "scripts").mkdir()
    launcher_payload = b"# reviewed source-only launcher\n"
    (root / "scripts/ir_r1_run.py").write_bytes(launcher_payload)
    (root / "scripts/ir_r1_controller.ps1").write_bytes(SYNTHETIC_IR_R1_CONTROLLER_BYTES)
    (root / "docs/CURRENT_PHASE.md").write_bytes(CURRENT_PHASE_IR_I1_BYTES)
    (root / "docs/PROJECT_MEMORY.md").write_bytes(b"# implementation memory\n")
    (root / "docs/timeline").mkdir()
    (root / "docs/timeline/PROJECT_TIMELINE.md").write_bytes(b"# implementation timeline\n")
    if ignore_governance:
        (root / ".gitignore").write_text(
            "docs/manifests/ir_r1_*.json\n",
            encoding="utf-8",
        )
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.name", "MRIE Offline Test")
    _git(root, "config", "user.email", "mrie-offline@example.invalid")
    _git(root, "config", "core.autocrlf", "false")
    _git(root, "add", "--all")
    _git(root, "commit", "-m", "reviewed implementation")
    implementation_commit = _git(root, "rev-parse", "HEAD").casefold()
    git_dir = root / ".git"
    implementation_tree = incremental_run_module._git_tree_entries(
        root, git_dir, implementation_commit
    )
    surface = {
        path: entry
        for path, entry in implementation_tree.items()
        if path not in incremental_run_module._IR_R1_MUTABLE_GOVERNANCE_PATHS
    }
    surface_sha256 = incremental_run_module._implementation_surface_sha256(root, git_dir, surface)
    launcher_sha256 = hashlib.sha256(launcher_payload).hexdigest().upper()
    if mismatched_launcher_hash:
        launcher_sha256 = "0" * 64
    (root / "docs/CURRENT_PHASE.md").write_bytes(current_phase_bytes)
    current_phase_sha256 = hashlib.sha256(current_phase_bytes).hexdigest().upper()
    authorized_at = NOW - timedelta(minutes=30)
    provisional = _authority_model(
        implementation_commit=implementation_commit,
        implementation_surface_sha256=surface_sha256,
        authorized_at=authorized_at,
        launcher_sha256=launcher_sha256,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=dependency_lock_sha256,
        current_phase_sha256=current_phase_sha256,
    )
    authorization = IRR1UserAuthorizationRecord(
        execution_scope_sha256=provisional.execution_scope_sha256,
        authorized_at=authorized_at,
    )
    review = IRR1IndependentReviewRecord(
        implementation_commit=implementation_commit,
        implementation_surface_sha256=surface_sha256,
        execution_scope_sha256=(
            "0" * 64 if mismatched_review_scope else provisional.execution_scope_sha256
        ),
        reviewed_at=authorized_at - timedelta(minutes=30),
    )
    authorization_payload = canonical_ir_r1_user_authorization_bytes(authorization)
    review_payload = canonical_ir_r1_review_bytes(review)
    authority = _authority_model(
        implementation_commit=implementation_commit,
        implementation_surface_sha256=surface_sha256,
        authorization_record_sha256=hashlib.sha256(authorization_payload).hexdigest().upper(),
        review_record_sha256=hashlib.sha256(review_payload).hexdigest().upper(),
        authorized_at=authorized_at,
        launcher_sha256=launcher_sha256,
        configuration_fingerprint=configuration_fingerprint,
        dependency_lock_sha256=dependency_lock_sha256,
        current_phase_sha256=current_phase_sha256,
    )
    authority_payload = canonical_ir_r1_authority_bytes(authority)
    manifest_root = root / "docs/manifests"
    manifest_root.mkdir(exist_ok=True)
    (root / IR_R1_AUTHORITY_RELATIVE_PATH).write_bytes(authority_payload)
    (root / IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH).write_bytes(review_payload)
    (root / IR_R1_USER_AUTHORIZATION_RELATIVE_PATH).write_bytes(authorization_payload)
    if commit_governance:
        _git(
            root,
            "add",
            "-f",
            IR_R1_AUTHORITY_RELATIVE_PATH.as_posix(),
            IR_R1_INDEPENDENT_REVIEW_RELATIVE_PATH.as_posix(),
            IR_R1_USER_AUTHORIZATION_RELATIVE_PATH.as_posix(),
            incremental_run_module.IR_R1_CURRENT_PHASE_RELATIVE_PATH.as_posix(),
        )
        _git(root, "commit", "-m", "tracked review and user authority")
    return root, authority, authority_payload, implementation_commit


def test_tracked_governance_binds_reviewed_implementation_across_governance_commit(
    tmp_path: Path,
) -> None:
    root, authority, payload, implementation_commit = _tracked_governance_root(tmp_path)

    governance = incremental_run_module._validate_tracked_ir_r1_governance(root, authority, payload)

    assert governance.review_record.implementation_commit == implementation_commit
    assert governance.implementation_surface_sha256 == authority.implementation_surface_sha256
    assert governance.authorization_record.execution_scope_sha256 == (
        authority.execution_scope_sha256
    )
    assert governance.current_phase_sha256 == authority.current_phase_sha256
    assert governance.head_commit != implementation_commit


@pytest.mark.parametrize(
    ("case", "committed_phase"),
    [
        (
            "tampered",
            b"**Active checkpoint:** `IR-R1`\xff\n",
        ),
        (
            "wrong",
            CURRENT_PHASE_IR_I1_BYTES,
        ),
        (
            "duplicate",
            CURRENT_PHASE_IR_R1_BYTES + b"**Active checkpoint:** `IR-R1`.\n",
        ),
        (
            "inline-duplicate",
            CURRENT_PHASE_IR_R1_BYTES
            + b"Note: **Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n",
        ),
        (
            "indented-duplicate",
            CURRENT_PHASE_IR_R1_BYTES
            + b"  **Active checkpoint:** `IR-I1 \xe2\x80\x94 Offline Implementation`.\n",
        ),
        (
            "ambiguous",
            b"**Active checkpoint:** `IR-R1 or IR-R2`.\n",
        ),
        (
            "ambiguous-later-checkpoint",
            b"**Active checkpoint:** `IR-R1 or Checkpoint 3C`.\n",
        ),
        (
            "ambiguous-later-phase",
            b"**Active checkpoint:** `IR-R1 and Phase 6`.\n",
        ),
    ],
)
def test_tracked_current_phase_semantics_fail_before_runtime_or_raw_access(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    committed_phase: bytes,
) -> None:
    root, authority, payload, _commit = _tracked_governance_root(
        tmp_path,
        current_phase_bytes=committed_phase,
    )
    reached: list[str] = []
    monkeypatch.setattr(
        incremental_run_module,
        "_attest_ir_r1_dependency_runtime",
        lambda _root: reached.append("dependency"),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: reached.append("raw"),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="CURRENT_PHASE"):
        incremental_run_module._validate_tracked_ir_r1_governance(root, authority, payload)

    assert reached == [], case
    assert not (root / "data/raw/yahoo").exists()


@pytest.mark.parametrize("case", ["missing", "stale"])
def test_missing_or_stale_tracked_current_phase_fails_closed(
    tmp_path: Path,
    case: str,
) -> None:
    root, authority, payload, _commit = _tracked_governance_root(tmp_path)
    current_phase_path = root / incremental_run_module.IR_R1_CURRENT_PHASE_RELATIVE_PATH
    if case == "missing":
        current_phase_path.unlink()
    else:
        current_phase_path.write_bytes(CURRENT_PHASE_IR_R1_BYTES + b"# stale worktree bytes\n")

    with pytest.raises(SourceAccessNotAuthorizedError, match="CURRENT_PHASE"):
        incremental_run_module._validate_tracked_ir_r1_governance(root, authority, payload)

    assert not (root / "data/raw/yahoo").exists()


def test_current_phase_drift_is_rechecked_at_last_pre_egress_runtime_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidate = tmp_path / "tracked-governance"
    monkeypatch.setattr(incremental_run_module, "AUTHORIZED_ROOT", candidate)
    root, authority_model, _payload, _commit = _tracked_governance_root(tmp_path)
    assert root == candidate
    validated = validate_ir_r1_cli_authority(
        cutoff_text=CUTOFF.isoformat(),
        run_id=RUN_ID,
        destination=IR_R1_RAW_DESTINATION,
        json_output=True,
        now=NOW,
    )
    assert validated.authority == authority_model
    current_phase_path = root / incremental_run_module.IR_R1_CURRENT_PHASE_RELATIVE_PATH
    current_phase_path.write_bytes(CURRENT_PHASE_IR_I1_BYTES)
    permit = incremental_run_module.IRR1SourceRuntimePermit(
        run_id=authority_model.run_id,
        authority_sha256=validated.content_sha256,
        launcher_sha256=authority_model.launcher_sha256,
        bootstrap_attestation_sha256=BOOTSTRAP_ATTESTATION_SHA256,
        inventory_sha256="A" * 64,
        dependency_runtime_schema_version=authority_model.dependency_runtime_schema_version,
        python_executable_sha256=authority_model.python_executable_sha256,
        dependency_runtime_inventory_sha256=(authority_model.dependency_runtime_inventory_sha256),
        python_runtime_identity_sha256=authority_model.python_runtime_identity_sha256,
        finder=object(),
        _seal=incremental_run_module._SOURCE_RUNTIME_PERMIT_SEAL,
    )
    reached: list[str] = []
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_ir_r1_source_runtime_environment",
        lambda *_args, **_kwargs: reached.append("runtime-environment"),
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="CURRENT_PHASE"):
        incremental_run_module._validate_ir_r1_source_runtime_permit(validated, permit)

    assert reached == []
    assert not (root / "data/raw/yahoo").exists()


def test_exact_tracked_runtime_evidence_and_binding_succeeds_offline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Accept one exact tracked runtime without source, raw, or network access."""
    candidate = create_governed_root(tmp_path / "tracked-governance")
    settings = load_settings(
        root=candidate,
        explicit={
            "source": {
                "network_enabled": True,
                "max_requests_per_minute": 30,
                "read_timeout_seconds": 30.0,
                "max_response_bytes": 10_000_000,
                "retry": {
                    "max_attempts": 3,
                    "base_backoff_seconds": 0.0,
                    "max_backoff_seconds": 10.0,
                    "jitter_seconds": 0.0,
                },
            }
        },
        environment={},
        expected_root=None,
        inspect_source_storage=False,
    )
    lock_payload = b"locked offline test\n"
    lock_sha256 = hashlib.sha256(lock_payload).hexdigest().upper()
    monkeypatch.setattr(incremental_run_module, "AUTHORIZED_ROOT", candidate)
    root, authority_model, _payload, _implementation_commit = _tracked_governance_root(
        tmp_path,
        configuration_fingerprint=settings.fingerprint(),
        dependency_lock_sha256=lock_sha256,
    )
    assert root == candidate
    validated = validate_ir_r1_cli_authority(
        cutoff_text=CUTOFF.isoformat(),
        run_id=RUN_ID,
        destination=IR_R1_RAW_DESTINATION,
        json_output=True,
        now=NOW,
    )
    assert validated.authority == authority_model
    assert validated.governance is not None

    frozen = validated.authority
    retained_identity = (
        frozen.dependency_runtime_schema_version,
        frozen.dependency_runtime_inventory_sha256,
        frozen.python_executable_sha256,
        frozen.python_runtime_identity_sha256,
        1,
    )
    finder = SimpleNamespace(
        find_spec=lambda *_args, **_kwargs: None,
        mrie_validate_dependency_runtime=lambda: retained_identity,
        mrie_validate_runtime_closure=lambda: RUNTIME_CLOSURE_IDENTITY,
    )
    monkeypatch.setattr(sys, "meta_path", [finder, *sys.meta_path])
    monkeypatch.setattr(
        incremental_run_module,
        "read_database_status",
        lambda _database, _root: SimpleNamespace(
            is_current=True,
            current_version=1,
            latest_version=1,
        ),
    )

    runtime = incremental_run_module.collect_ir_r1_runtime_evidence(
        settings,
        validated,
    )

    assert runtime.governance == validated.governance
    assert runtime.dependency_lock_sha256 == lock_sha256
    assert runtime.dependency_runtime_schema_version == retained_identity[0]
    assert runtime.dependency_runtime_inventory_sha256 == retained_identity[1]
    assert runtime.python_executable_sha256 == retained_identity[2]
    assert runtime.python_runtime_identity_sha256 == retained_identity[3]
    assert runtime.warehouse_schema_version == 1
    assert (
        incremental_run_module._validate_runtime_binding(
            settings,
            validated,
            runtime,
        )
        == root
    )
    assert not (root / "data/raw/yahoo").exists()


def test_untracked_or_ignored_governance_records_never_authorize_run(
    tmp_path: Path,
) -> None:
    untracked_root, untracked_authority, untracked_payload, _commit = _tracked_governance_root(
        tmp_path / "untracked", commit_governance=False
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="clean committed worktree"):
        incremental_run_module._validate_tracked_ir_r1_governance(
            untracked_root, untracked_authority, untracked_payload
        )

    ignored_root, ignored_authority, ignored_payload, _commit = _tracked_governance_root(
        tmp_path / "ignored",
        ignore_governance=True,
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="ignored Git paths"):
        incremental_run_module._validate_tracked_ir_r1_governance(
            ignored_root, ignored_authority, ignored_payload
        )


def test_missing_stale_or_semantically_mismatched_governance_fails_closed(
    tmp_path: Path,
) -> None:
    missing_root, missing_authority, missing_payload, _commit = _tracked_governance_root(
        tmp_path / "missing"
    )
    (missing_root / IR_R1_USER_AUTHORIZATION_RELATIVE_PATH).unlink()
    with pytest.raises(
        SourceAccessNotAuthorizedError, match="user authorization artifact is absent"
    ):
        incremental_run_module._validate_tracked_ir_r1_governance(
            missing_root, missing_authority, missing_payload
        )

    stale_root, stale_authority, stale_payload, _commit = _tracked_governance_root(
        tmp_path / "stale"
    )
    stale_record = IRR1UserAuthorizationRecord(
        execution_scope_sha256=stale_authority.execution_scope_sha256,
        authorized_at=stale_authority.authorized_at - timedelta(seconds=1),
    )
    (stale_root / IR_R1_USER_AUTHORIZATION_RELATIVE_PATH).write_bytes(
        canonical_ir_r1_user_authorization_bytes(stale_record)
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="do not reconcile"):
        incremental_run_module._validate_tracked_ir_r1_governance(
            stale_root, stale_authority, stale_payload
        )

    mismatch_root, mismatch_authority, mismatch_payload, _commit = _tracked_governance_root(
        tmp_path / "mismatch",
        mismatched_review_scope=True,
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="do not reconcile"):
        incremental_run_module._validate_tracked_ir_r1_governance(
            mismatch_root, mismatch_authority, mismatch_payload
        )


def test_committed_runtime_drift_after_review_is_rejected(
    tmp_path: Path,
) -> None:
    root, authority, payload, _commit = _tracked_governance_root(tmp_path)
    (root / "src/runtime.py").write_bytes(b"VALUE = 'drifted'\n")
    _git(root, "add", "src/runtime.py")
    _git(root, "commit", "-m", "unreviewed runtime drift")

    with pytest.raises(SourceAccessNotAuthorizedError, match="differs from review"):
        incremental_run_module._validate_tracked_ir_r1_governance(root, authority, payload)


def test_reviewed_source_only_launcher_hash_mismatch_is_rejected(tmp_path: Path) -> None:
    root, authority, payload, _commit = _tracked_governance_root(
        tmp_path,
        mismatched_launcher_hash=True,
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match="launcher identity"):
        incremental_run_module._validate_tracked_ir_r1_governance(root, authority, payload)


def test_cli_authority_selection_ignores_outside_working_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "reports").mkdir()
    (outside / "reports/ir_r1_frozen_runtime_authority.json").write_bytes(
        canonical_ir_r1_authority_bytes(_authority_model())
    )
    observed: list[tuple[Path, Path]] = []

    def selected_path(path: Path, root: Path) -> bytes:
        observed.append((path, root))
        raise SourceAccessNotAuthorizedError("selected exact authorized root")

    monkeypatch.chdir(outside)
    monkeypatch.setattr(incremental_run_module, "_read_authority_candidate", selected_path)
    with pytest.raises(SourceAccessNotAuthorizedError, match="selected exact authorized root"):
        validate_ir_r1_cli_authority(
            cutoff_text="invalid",
            run_id="invalid",
            destination="../escape",
            json_output=False,
            now=NOW,
        )

    assert observed == [
        (
            AUTHORIZED_ROOT / incremental_run_module.IR_R1_AUTHORITY_RELATIVE_PATH,
            AUTHORIZED_ROOT,
        )
    ]


def test_outside_authority_path_is_rejected_before_any_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    outside = tmp_path / "outside-authority.json"
    outside.write_bytes(canonical_ir_r1_authority_bytes(_authority_model()))

    def forbidden_read(_path: Path, _root: Path) -> bytes:
        raise AssertionError("outside authority path reached content access")

    monkeypatch.setattr(incremental_run_module, "_read_authority_candidate", forbidden_read)
    with pytest.raises(SourceAccessNotAuthorizedError, match="exact authorized MRIE root"):
        validate_ir_r1_cli_authority(
            cutoff_text=CUTOFF.isoformat(),
            run_id=RUN_ID,
            destination=IR_R1_RAW_DESTINATION,
            json_output=True,
            now=NOW,
            authority_path=outside,
        )


def test_reparse_authority_is_rejected_before_content_access(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = AUTHORIZED_ROOT / incremental_run_module.IR_R1_AUTHORITY_RELATIVE_PATH
    original_lstat = os.lstat

    def reparse_lstat(path: os.PathLike[str] | str) -> os.stat_result | SimpleNamespace:
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(expected)):
            return SimpleNamespace(
                st_mode=stat.S_IFREG,
                st_nlink=1,
                st_size=1,
                st_file_attributes=getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400),
            )
        return original_lstat(path)

    def forbidden_content(*_args: object, **_kwargs: object) -> bytes:
        raise AssertionError("reparse authority reached governed content read")

    monkeypatch.setattr(os, "lstat", reparse_lstat)
    monkeypatch.setattr(incremental_run_module, "safe_read_bytes", forbidden_content)
    with pytest.raises(SourceAccessNotAuthorizedError, match="cannot be read safely"):
        incremental_run_module._read_authority_candidate(expected, AUTHORIZED_ROOT)


@pytest.mark.parametrize(
    ("cutoff_text", "run_id", "destination", "json_output"),
    [
        ("2026-09-03", RUN_ID, IR_R1_RAW_DESTINATION, True),
        (CUTOFF.isoformat(), f"{RUN_ID}-other", IR_R1_RAW_DESTINATION, True),
        (CUTOFF.isoformat(), RUN_ID, "data/raw/other", True),
        (CUTOFF.isoformat(), RUN_ID, IR_R1_RAW_DESTINATION, False),
    ],
)
def test_authority_rejects_any_exact_command_scope_mismatch(
    cutoff_text: str,
    run_id: str,
    destination: str,
    json_output: bool,
) -> None:
    with pytest.raises(SourceAccessNotAuthorizedError, match="RUN command"):
        validate_ir_r1_cli_authority(
            cutoff_text=cutoff_text,
            run_id=run_id,
            destination=destination,
            json_output=json_output,
            now=NOW,
            authority_bytes=canonical_ir_r1_authority_bytes(_authority_model()),
        )


class NoContactLiveClient:
    mode = SourceClientMode.LIVE

    def __init__(self, ledger: ImmutableAttemptLedger, clock: AdvancingClock) -> None:
        self._ledger = ledger
        self._clock = clock
        self.calls = 0

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingHistoryLike:
        self.calls += 1
        egress = self._ledger.reserve_egress(
            adapter_reservation,
            endpoint_identity_for(request.symbol),
            self._clock(),
        )
        self._ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=self._clock(),
        )
        return cast(PendingHistoryLike, object())


class NoContactDestination(LiveIncrementalRawDestination):
    def __init__(self, authority: ValidatedIRR1Authority) -> None:
        self._authority = authority
        object.__setattr__(self, "mode", IncrementalDestinationMode.LIVE_RAW)
        self.prepared: list[str] = []
        self.publication_calls = 0

    def prepare_attempt(
        self,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        assert adapter_reservation.symbol == request.symbol
        self.prepared.append(request.symbol)

    def publish_instrument(
        self,
        request: HistoryRequest,
        fetched: PendingHistoryLike,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> InstrumentPublication:
        self.publication_calls += 1
        del request, fetched, adapter_reservation
        raise AssertionError("NO_CONTACT fetch reached destination publication")

    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[InstrumentPublication, ...],
        attempt_summary: object,
    ) -> str:
        del plan, publications, attempt_summary
        raise AssertionError("NO_CONTACT live success reached child publication")


def test_run_rejects_forged_live_success_without_contacted_evidence(tmp_path: Path) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    clock = AdvancingClock()
    client = NoContactLiveClient(ledger, clock)
    destination = NoContactDestination(authority)

    with pytest.raises(SourceAccessNotAuthorizedError, match="CONTACTED evidence"):
        run_authorized_incremental_acquisition(
            authority,
            client=client,
            destination=destination,
            ledger=ledger,
            clock=clock,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    assert client.calls == 1
    assert destination.prepared == ["XLK"]
    assert destination.publication_calls == 0
    attempts = ledger.verified_adapter_attempts(require_complete=False)
    assert len(attempts) == 1
    assert attempts[0].egress_disposition is not None
    assert attempts[0].egress_disposition.disposition is EgressDisposition.NO_CONTACT
    assert attempts[0].outcome.outcome is AdapterOutcome.TERMINAL_FAILURE


@dataclass(frozen=True, slots=True)
class ScriptedPending:
    request: HistoryRequest
    receipt: YahooChartReceipt
    page: ProviderPage
    failure_kind: ProviderFailureKind | None = None
    alignment_failure: bool = False

    def to_provider_page(self) -> ProviderPage:
        if self.failure_kind is not None:
            raise ProviderRequestFailure(
                self.failure_kind,
                retry_after_seconds=self.receipt.retry_after_seconds,
            )
        if self.alignment_failure:
            raise SourceResponseError("scripted malformed aligned response")
        return self.page


@dataclass(slots=True)
class ScriptedLiveClient:
    ledger: ImmutableAttemptLedger
    sessions: tuple[XNYSSession, ...]
    clock: Callable[[], datetime]
    mode: SourceClientMode = SourceClientMode.LIVE
    inject_failures: bool = True
    calls: list[tuple[str, int]] = field(default_factory=list)
    payloads: list[bytes] = field(default_factory=list)
    closed: bool = False

    def _pending(
        self,
        request: HistoryRequest,
        *,
        started: datetime,
        completed: datetime,
        status_code: int,
        failure_kind: ProviderFailureKind | None = None,
        retry_after_seconds: float | None = None,
        alignment_failure: bool = False,
        content_type_override: str | None = None,
    ) -> ScriptedPending:
        attempt = sum(1 for symbol, _ordinal in self.calls if symbol == request.symbol)
        safe_url = endpoint_identity_for(request.symbol)
        if failure_kind is None and not alignment_failure:
            raw, aligned = _fixture_documents(request.symbol, self.sessions)
            content_type = "application/json"
        else:
            raw = (
                f'{{"symbol":"{request.symbol}","attempt":{attempt},"status":{status_code}}}'
            ).encode("ascii")
            aligned = b"{}"
            content_type = "application/json" if alignment_failure else "text/plain"
        if content_type_override is not None:
            content_type = content_type_override
        self.payloads.append(raw)
        receipt = YahooChartReceipt(
            symbol=request.symbol,
            safe_url=safe_url,
            payload=raw,
            content_type=content_type,
            content_sha256=hashlib.sha256(raw).hexdigest().upper(),
            byte_count=len(raw),
            retrieval_started_at=started,
            retrieval_time=completed,
            status_code=status_code,
            retry_after_seconds=retry_after_seconds,
        )
        return ScriptedPending(
            request=request,
            receipt=receipt,
            page=ProviderPage(
                cursor=None,
                next_cursor=None,
                payload=aligned,
                content_type="application/json",
                request_identity=safe_url,
                final_url=safe_url,
                retrieval_started_at=started,
                retrieval_time=completed,
                complete=True,
            ),
            failure_kind=failure_kind,
            alignment_failure=alignment_failure,
        )

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingHistoryLike:
        self.calls.append((request.symbol, adapter_reservation.symbol_attempt_ordinal))
        started = self.clock()
        egress = self.ledger.reserve_egress(
            adapter_reservation,
            endpoint_identity_for(request.symbol),
            self.clock(),
        )
        self.ledger.record_egress_disposition(
            egress,
            EgressDisposition.CONTACTED,
            recorded_at=self.clock(),
        )
        completed = self.clock()
        attempt = adapter_reservation.symbol_attempt_ordinal
        if self.inject_failures and request.symbol == "XLK" and attempt == 1:
            return self._pending(
                request,
                started=started,
                completed=completed,
                status_code=429,
                failure_kind=ProviderFailureKind.THROTTLED,
                retry_after_seconds=2.0,
            )
        if self.inject_failures and request.symbol == "XLK" and attempt == 2:
            return self._pending(
                request,
                started=started,
                completed=completed,
                status_code=503,
                failure_kind=ProviderFailureKind.TIMEOUT,
            )
        if self.inject_failures and request.symbol == "XLF" and attempt == 1:
            return self._pending(
                request,
                started=started,
                completed=completed,
                status_code=200,
                content_type_override="",
            )
        if self.inject_failures and request.symbol == "XLF" and attempt == 2:
            return self._pending(
                request,
                started=started,
                completed=completed,
                status_code=401,
                failure_kind=ProviderFailureKind.UNAUTHORIZED,
            )
        return self._pending(
            request,
            started=started,
            completed=completed,
            status_code=200,
        )

    def close(self) -> None:
        """Record deterministic client cleanup without external side effects."""
        self.closed = True


@dataclass(slots=True)
class NoContactCrashClient:
    """Create durable NO_CONTACT evidence before a synthetic interruption."""

    ledger: ImmutableAttemptLedger
    clock: Callable[[], datetime]
    mode: SourceClientMode = SourceClientMode.LIVE
    calls: list[tuple[str, int]] = field(default_factory=list)
    closed: bool = False

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingHistoryLike:
        self.calls.append((request.symbol, adapter_reservation.symbol_attempt_ordinal))
        egress = self.ledger.reserve_egress(
            adapter_reservation,
            endpoint_identity_for(request.symbol),
            self.clock(),
        )
        self.ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=self.clock(),
        )
        raise ProviderRequestFailure(ProviderFailureKind.TIMEOUT)

    def close(self) -> None:
        self.closed = True


def test_execute_frozen_ir_r1_completes_and_recovers_in_isolated_synthetic_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Exercise the complete future RUN composition without external contact."""
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    observed_parent_modes: list[bool] = []

    def load_parent(
        observed_root: Path,
        *,
        allow_child_evidence: bool,
    ) -> incremental_run_module.LiveParentEvidence:
        assert observed_root == root
        observed_parent_modes.append(allow_child_evidence)
        return parent

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        load_parent,
    )
    clock = AdvancingClock()
    clients: list[ScriptedLiveClient] = []

    def client_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        client = ScriptedLiveClient(
            ledger,
            xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
            clock,
            inject_failures=False,
        )
        clients.append(client)
        return cast(GovernedIncrementalHistoryClient[PendingHistoryLike], client)

    result = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
        runtime_collector=lambda _settings, _authority: cast(
            incremental_run_module.IRR1RuntimeEvidence,
            object(),
        ),
        client_factory=client_factory,
        synthetic_execution_permit=permit,
    )

    assert result.run_id == RUN_ID
    assert result.snapshot_id == f"snapshot-{RUN_ID}"
    assert result.instrument_count == len(CORE_UNIVERSE_SYMBOLS)
    assert result.session_count_per_symbol == len(xnys_sessions(FROZEN_HISTORY_START, CUTOFF))
    assert result.response_attempt_count == len(CORE_UNIVERSE_SYMBOLS)
    assert result.adapter_attempt_count == len(CORE_UNIVERSE_SYMBOLS)
    assert result.http_egress_count == len(CORE_UNIVERSE_SYMBOLS)
    assert result.authority_consumed is True
    assert result.inventory_status == "PASS"
    assert result.recovered_without_contact is False
    assert len(clients) == 1
    assert clients[0].closed is True
    assert clients[0].calls == [(symbol, 1) for symbol in CORE_UNIVERSE_SYMBOLS]

    def reject_recontact(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        pytest.fail("sealed recovery constructed a client")

    recovered = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=AdvancingClock(clock.value + timedelta(minutes=5)),
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
        runtime_collector=lambda _settings, _authority: cast(
            incremental_run_module.IRR1RuntimeEvidence,
            object(),
        ),
        client_factory=reject_recontact,
        synthetic_execution_permit=permit,
    )

    assert recovered == dataclass_replace(
        result,
        recovered_without_contact=True,
    )
    assert observed_parent_modes == [False, True]


def test_execute_frozen_ir_r1_recovers_no_contact_unsealed_and_sealed_lifecycle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Recover two crash boundaries without replaying a possible external contact."""
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / "project",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    observed_parent_modes: list[bool] = []

    def load_parent(
        observed_root: Path,
        *,
        allow_child_evidence: bool,
        wip_anchor: object | None = None,
    ) -> incremental_run_module.LiveParentEvidence:
        assert observed_root == root
        assert wip_anchor is None or allow_child_evidence
        observed_parent_modes.append(allow_child_evidence)
        return parent

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        load_parent,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )
    crash_clients: list[NoContactCrashClient] = []

    def crash_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        client = NoContactCrashClient(ledger, clock)
        crash_clients.append(client)
        return cast(GovernedIncrementalHistoryClient[PendingHistoryLike], client)

    real_record_outcome = ImmutableAttemptLedger.record_adapter_outcome
    outcome_interrupted = False

    def interrupt_before_first_outcome(
        ledger: ImmutableAttemptLedger,
        reservation: AdapterAttemptReservation,
        outcome: AdapterOutcome,
        *,
        detail_code: str,
        recorded_at: datetime,
    ) -> object:
        nonlocal outcome_interrupted
        if ledger.run_id == RUN_ID and not outcome_interrupted:
            outcome_interrupted = True
            raise KeyboardInterrupt("synthetic interruption before adapter outcome")
        return real_record_outcome(
            ledger,
            reservation,
            outcome,
            detail_code=detail_code,
            recorded_at=recorded_at,
        )

    with monkeypatch.context() as interruption:
        interruption.setattr(
            ImmutableAttemptLedger,
            "record_adapter_outcome",
            interrupt_before_first_outcome,
        )
        with pytest.raises(KeyboardInterrupt, match="before adapter outcome"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=crash_factory,
                synthetic_execution_permit=permit,
            )

    ledger_path = root / "data/raw/yahoo/attempt-ledgers" / RUN_ID
    ledger = ImmutableAttemptLedger(
        root,
        ledger_path,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
        create_missing_directories=False,
    )
    assert outcome_interrupted is True
    assert crash_clients[0].calls == [("XLK", 1)]
    assert crash_clients[0].closed is True
    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    assert not (ledger_path / "summary.json").exists()

    completing_clients: list[ScriptedLiveClient] = []

    def completing_factory(
        bound_ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        client = ScriptedLiveClient(
            bound_ledger,
            xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
            clock,
            inject_failures=False,
        )
        completing_clients.append(client)
        return cast(GovernedIncrementalHistoryClient[PendingHistoryLike], client)

    real_summarize = ImmutableAttemptLedger.summarize
    summary_interrupted = False

    def interrupt_before_complete_summary(
        bound_ledger: ImmutableAttemptLedger,
        *,
        require_complete: bool,
        recorded_at: datetime,
    ) -> object:
        nonlocal summary_interrupted
        if bound_ledger.run_id == RUN_ID and require_complete and not summary_interrupted:
            summary_interrupted = True
            raise KeyboardInterrupt("synthetic interruption before complete summary")
        return real_summarize(
            bound_ledger,
            require_complete=require_complete,
            recorded_at=recorded_at,
        )

    with monkeypatch.context() as interruption:
        interruption.setattr(
            ImmutableAttemptLedger,
            "summarize",
            interrupt_before_complete_summary,
        )
        with pytest.raises(KeyboardInterrupt, match="before complete summary"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=completing_factory,
                synthetic_execution_permit=permit,
            )

    assert summary_interrupted is True
    assert completing_clients[0].closed is True
    assert completing_clients[0].calls == [
        ("XLK", 2),
        *((symbol, 1) for symbol in CORE_UNIVERSE_SYMBOLS[1:]),
    ]
    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.UNSEALED_COMPLETE
    assert not (ledger_path / "summary.json").exists()

    def reject_recontact(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        pytest.fail("complete recovery constructed a client")

    recovered = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
        runtime_collector=runtime_collector,
        client_factory=reject_recontact,
        synthetic_execution_permit=permit,
    )
    assert recovered.instrument_count == len(CORE_UNIVERSE_SYMBOLS)
    assert recovered.response_attempt_count == len(CORE_UNIVERSE_SYMBOLS)
    assert recovered.adapter_attempt_count == len(CORE_UNIVERSE_SYMBOLS) + 1
    assert recovered.http_egress_count == len(CORE_UNIVERSE_SYMBOLS) + 1
    assert recovered.authority_consumed is True
    assert recovered.inventory_status == "PASS"
    assert recovered.recovered_without_contact is True
    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.SEALED_COMPLETE
    summary_bytes = (ledger_path / "summary.json").read_bytes()
    sealed = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
        runtime_collector=runtime_collector,
        client_factory=reject_recontact,
        synthetic_execution_permit=permit,
    )
    assert sealed == recovered
    assert (ledger_path / "summary.json").read_bytes() == summary_bytes
    assert observed_parent_modes == [False, True, True, True]


def test_real_loader_refuses_foreign_baseline_union_before_any_current_run_write(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An activated baseline is resumable only under its exact frozen union identity."""
    root = create_governed_root(
        tmp_path / "real-loader-foreign-baseline-union",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(
        root,
        parent,
        union_inventory_id="raw-union-foreign-baseline-20260904",
    )
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )
    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    plan_path = incremental_run_module._manifest_identity_path(
        raw_path,
        ManifestKind.PLAN,
        authority.plan.plan_manifest_id,
    )
    ledger_path = raw_path / "attempt-ledgers" / RUN_ID
    raw_before = _namespace_snapshot(raw_path)
    inventory_before = _namespace_snapshot(inventory_path)
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("foreign baseline activation constructed a client")

    with pytest.raises(ImmutableWriteError, match="active baseline anchor changed"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=runtime_collector,
            client_factory=forbidden_factory,
            synthetic_execution_permit=permit,
        )

    assert constructed == []
    assert not plan_path.exists()
    assert not ledger_path.exists()
    assert _namespace_snapshot(raw_path) == raw_before
    assert _namespace_snapshot(inventory_path) == inventory_before


@pytest.mark.parametrize(
    ("publish_current_plan", "foreign_ledger"),
    [(False, False), (True, False), (True, True)],
    ids=("no-current-evidence", "exact-plan-no-ledger", "exact-plan-foreign-ledger"),
)
def test_real_loader_refuses_foreign_two_vintage_union_before_any_current_run_write(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    publish_current_plan: bool,
    foreign_ledger: bool,
) -> None:
    """A valid unrelated child union cannot bootstrap the current frozen run."""
    root = create_governed_root(
        tmp_path / "real-loader-foreign-two-vintage",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    _activate_foreign_two_vintage_union(
        root,
        parent,
        current_plan=authority.plan if publish_current_plan else None,
        foreign_ledger=foreign_ledger,
    )
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )
    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    plan_path = incremental_run_module._manifest_identity_path(
        raw_path,
        ManifestKind.PLAN,
        authority.plan.plan_manifest_id,
    )
    ledger_path = raw_path / "attempt-ledgers" / RUN_ID
    raw_before = _namespace_snapshot(raw_path)
    inventory_before = _namespace_snapshot(inventory_path)
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("foreign completed activation constructed a client")

    with pytest.raises(
        ImmutableWriteError,
        match="lacks exact current completion evidence",
    ):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=runtime_collector,
            client_factory=forbidden_factory,
            synthetic_execution_permit=permit,
        )

    assert constructed == []
    assert plan_path.exists() is publish_current_plan
    assert not ledger_path.exists()
    assert _namespace_snapshot(raw_path) == raw_before
    assert _namespace_snapshot(inventory_path) == inventory_before


@pytest.mark.parametrize(
    "active_variant",
    ["wrong-union", "wrong-child", "extra-third"],
)
def test_real_loader_refuses_nonexact_completed_activation_without_mutation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    active_variant: str,
) -> None:
    """Only the exact authority-bound two-vintage completion is recoverable."""
    root = create_governed_root(
        tmp_path / f"real-loader-completed-{active_variant}",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )

    def offline_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        return cast(
            GovernedIncrementalHistoryClient[PendingHistoryLike],
            ScriptedLiveClient(
                ledger,
                xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
                clock,
                inject_failures=False,
            ),
        )

    real_publish_inventory = publish_versioned_raw_inventory

    def interrupt_before_activation(
        observed_root: Path,
        manifest_path: Path,
        *,
        raw_path: Path,
        activation_mode: RawInventoryActivationMode,
        vintages: tuple[RawVintageInventoryManifest, ...],
        union: RawUnionInventoryManifest,
        admitted_baseline_report: RawInventoryReport | None = None,
    ) -> PublishedRawInventorySet:
        if len(vintages) == 2:
            raise KeyboardInterrupt("synthetic interruption before exact activation")
        return real_publish_inventory(
            observed_root,
            manifest_path,
            raw_path=raw_path,
            activation_mode=activation_mode,
            vintages=vintages,
            union=union,
            admitted_baseline_report=admitted_baseline_report,
        )

    with monkeypatch.context() as interruption:
        interruption.setattr(
            incremental_run_module,
            "publish_versioned_raw_inventory",
            interrupt_before_activation,
        )
        with pytest.raises(KeyboardInterrupt, match="before exact activation"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=offline_factory,
                synthetic_execution_permit=permit,
            )

    raw_path = root / "data/raw/yahoo"
    inventory_path = root / "data/manifests/raw-inventory"
    entries, findings = inventory_raw_tree(root, raw_path)
    assert findings == ()
    baseline_paths = {entry.relative_path for entry in parent.baseline_inventory.entries}
    child_path = incremental_run_module._manifest_identity_path(
        raw_path,
        ManifestKind.CHILD_SNAPSHOT,
        authority.authority.snapshot_id,
    )
    child_payload = child_path.read_bytes()
    exact_child = build_raw_vintage_inventory(
        inventory_id=f"raw-inventory-{authority.authority.snapshot_id}",
        snapshot_id=authority.authority.snapshot_id,
        snapshot_manifest_sha256=hashlib.sha256(child_payload).hexdigest().upper(),
        entries=raw_inventory_file_identities(
            tuple(entry for entry in entries if entry.relative_path not in baseline_paths)
        ),
    )
    activated_child = (
        dataclass_replace(
            exact_child,
            inventory_id="raw-inventory-wrong-current-child-20260904",
        )
        if active_variant == "wrong-child"
        else exact_child
    )
    initial_union = verification_module.build_raw_union_inventory(
        union_inventory_id=(
            "raw-union-wrong-current-run-20260904"
            if active_variant == "wrong-union"
            else f"raw-union-{RUN_ID}"
        ),
        vintages=(parent.baseline_inventory, activated_child),
    )
    verification_module.publish_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
        raw_path=raw_path,
        activation_mode="SYNTHETIC_REHEARSAL",
        vintages=(parent.baseline_inventory, activated_child),
        union=initial_union,
    )

    if active_variant == "extra-third":
        foreign_snapshot = parent.graph.snapshot_model.model_copy(
            update={
                "snapshot_id": "snapshot-foreign-third-20260904",
                "parent_snapshot_id": parent.graph.snapshot_model.snapshot_id,
                "run_id": "foreign-third-20260904",
            }
        )
        publication = ImmutableManifestStore(root, raw_path / "manifests").publish(foreign_snapshot)
        third = build_raw_vintage_inventory(
            inventory_id="raw-inventory-foreign-third-20260904",
            snapshot_id=foreign_snapshot.snapshot_id,
            snapshot_manifest_sha256=publication.content_sha256,
            entries=raw_inventory_file_identities(
                tuple(
                    entry
                    for entry in inventory_raw_tree(root, raw_path)[0]
                    if entry.relative_path
                    not in {item.relative_path for item in initial_union.entries}
                )
            ),
        )
        extended_union = verification_module.build_raw_union_inventory(
            union_inventory_id=f"raw-union-{RUN_ID}-foreign-third",
            vintages=(parent.baseline_inventory, exact_child, third),
        )
        verification_module.publish_versioned_raw_inventory(
            root,
            Path("data/manifests/raw-inventory"),
            raw_path=raw_path,
            activation_mode="SYNTHETIC_REHEARSAL",
            vintages=(parent.baseline_inventory, exact_child, third),
            union=extended_union,
        )

    loaded = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded is not None
    report = verification_module.verify_versioned_raw_inventory(
        root,
        raw_path,
        vintages=loaded[0],
        union=loaded[1],
    )
    assert report.status == "PASS"
    assert report.findings == ()

    ledger_path = raw_path / "attempt-ledgers" / RUN_ID
    raw_before = _namespace_snapshot(raw_path)
    inventory_before = _namespace_snapshot(inventory_path)
    egress_before = _namespace_snapshot(ledger_path / "egress")
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("nonexact completed activation constructed a client")

    with pytest.raises(ImmutableWriteError, match="exact current"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=runtime_collector,
            client_factory=forbidden_factory,
            synthetic_execution_permit=permit,
        )

    assert constructed == []
    assert _namespace_snapshot(raw_path) == raw_before
    assert _namespace_snapshot(inventory_path) == inventory_before
    assert _namespace_snapshot(ledger_path / "egress") == egress_before


def test_real_loader_recovers_after_plan_publication_without_unintended_network(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A baseline-plus-plan WIP tree is exact, resumable, and rejects residue."""
    root = create_governed_root(
        tmp_path / "real-loader-plan",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )
    real_publish = ImmutableManifestStore.publish
    interrupted = False

    def interrupt_after_plan(
        store: ImmutableManifestStore,
        manifest: object,
    ) -> object:
        nonlocal interrupted
        published = real_publish(store, cast(Any, manifest))
        if manifest == authority.plan and not interrupted:
            interrupted = True
            raise KeyboardInterrupt("synthetic interruption after plan publication")
        return published

    with monkeypatch.context() as interruption:
        interruption.setattr(ImmutableManifestStore, "publish", interrupt_after_plan)
        with pytest.raises(KeyboardInterrupt, match="after plan publication"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                runtime_collector=runtime_collector,
                client_factory=lambda _ledger: pytest.fail(
                    "plan-publication interruption constructed a client"
                ),
                synthetic_execution_permit=permit,
            )

    assert interrupted is True
    raw_path = root / "data/raw/yahoo"
    assert not (raw_path / "attempt-ledgers" / RUN_ID).exists()
    loaded = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded is not None and len(loaded[0]) == 1

    foreign = raw_path / "foreign-recovery-residue.bin"
    foreign.write_bytes(b"foreign")
    with pytest.raises(ImmutableWriteError, match="foreign, missing, or unbound"):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=runtime_collector,
            client_factory=lambda _ledger: pytest.fail("foreign WIP residue constructed a client"),
            synthetic_execution_permit=permit,
        )
    foreign.unlink()

    clients: list[ScriptedLiveClient] = []

    def offline_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        client = ScriptedLiveClient(
            ledger,
            xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
            clock,
            inject_failures=False,
        )
        clients.append(client)
        return cast(GovernedIncrementalHistoryClient[PendingHistoryLike], client)

    result = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
        runtime_collector=runtime_collector,
        client_factory=offline_factory,
        synthetic_execution_permit=permit,
    )
    assert result.inventory_status == "PASS"
    assert result.recovered_without_contact is False
    assert len(clients) == 1
    assert clients[0].calls == [(symbol, 1) for symbol in CORE_UNIVERSE_SYMBOLS]


def test_real_loader_recovers_sealed_summary_without_client_or_new_egress(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A sealed complete ledger can finalize from exact immutable response evidence."""
    root = create_governed_root(
        tmp_path / "real-loader-summary",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )

    def offline_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        return cast(
            GovernedIncrementalHistoryClient[PendingHistoryLike],
            ScriptedLiveClient(
                ledger,
                xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
                clock,
                inject_failures=False,
            ),
        )

    def interrupt_after_summary(
        _destination: LiveIncrementalRawDestination,
        _plan: IncrementalAcquisitionPlan,
        _publications: tuple[InstrumentPublication, ...],
        summary: object,
    ) -> str:
        assert cast(Any, summary).path.is_file()
        raise KeyboardInterrupt("synthetic interruption after sealed summary")

    with monkeypatch.context() as interruption:
        interruption.setattr(
            LiveIncrementalRawDestination,
            "publish_complete",
            interrupt_after_summary,
        )
        with pytest.raises(KeyboardInterrupt, match="after sealed summary"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=offline_factory,
                synthetic_execution_permit=permit,
            )

    ledger_path = root / "data/raw/yahoo/attempt-ledgers" / RUN_ID
    before_egress = _namespace_snapshot(ledger_path / "egress")
    summary_bytes = (ledger_path / "summary.json").read_bytes()
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("sealed-summary recovery constructed a client")

    recovered = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        runtime_collector=runtime_collector,
        client_factory=forbidden_factory,
        synthetic_execution_permit=permit,
    )
    assert recovered.recovered_without_contact is True
    assert recovered.inventory_status == "PASS"
    assert constructed == []
    assert _namespace_snapshot(ledger_path / "egress") == before_egress
    assert (ledger_path / "summary.json").read_bytes() == summary_bytes


@pytest.mark.parametrize(
    "terminal_prefix",
    ["quality", "quality-and-run"],
)
def test_real_loader_recovers_terminal_manifest_prefix_without_client_or_new_egress(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    terminal_prefix: str,
) -> None:
    """Ordered quality/run prefixes remain exact non-contact recovery states."""
    root = create_governed_root(
        tmp_path / f"real-loader-{terminal_prefix}",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )

    def offline_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        return cast(
            GovernedIncrementalHistoryClient[PendingHistoryLike],
            ScriptedLiveClient(
                ledger,
                xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
                clock,
                inject_failures=False,
            ),
        )

    real_publish = ImmutableManifestStore.publish
    interrupted = False

    def interrupt_after_terminal_prefix(
        store: ImmutableManifestStore,
        manifest: object,
    ) -> object:
        nonlocal interrupted
        published = real_publish(store, cast(Any, manifest))
        reached_prefix = (terminal_prefix == "quality" and type(manifest) is QualityManifest) or (
            terminal_prefix == "quality-and-run"
            and type(manifest) is RunManifest
            and manifest.status == "COMPLETE"
        )
        if reached_prefix and not interrupted:
            interrupted = True
            raise KeyboardInterrupt(f"synthetic interruption after {terminal_prefix}")
        return published

    with monkeypatch.context() as interruption:
        interruption.setattr(
            ImmutableManifestStore,
            "publish",
            interrupt_after_terminal_prefix,
        )
        with pytest.raises(KeyboardInterrupt, match=f"after {terminal_prefix}"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=offline_factory,
                synthetic_execution_permit=permit,
            )

    assert interrupted is True
    loaded_before = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_before is not None and len(loaded_before[0]) == 1
    ledger_path = root / "data/raw/yahoo/attempt-ledgers" / RUN_ID
    before_egress = _namespace_snapshot(ledger_path / "egress")
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("terminal-prefix recovery constructed a client")

    recovered = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        runtime_collector=runtime_collector,
        client_factory=forbidden_factory,
        synthetic_execution_permit=permit,
    )
    assert recovered.recovered_without_contact is True
    assert recovered.inventory_status == "PASS"
    assert constructed == []
    assert _namespace_snapshot(ledger_path / "egress") == before_egress
    loaded_after = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_after is not None and len(loaded_after[0]) == 2


def test_real_loader_recovers_child_before_inventory_activation_without_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A publish-last child remains recoverable while its baseline union is active."""
    root = create_governed_root(
        tmp_path / "real-loader-child",
        synthetic_rehearsal=True,
    )
    parent = _synthetic_live_parent(root)
    _activate_real_loader_baseline(root, parent)
    authority = _real_loader_authority(monkeypatch, parent)
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(root, authority)
    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    clock = AdvancingClock()
    runtime_collector = lambda _settings, _authority: cast(  # noqa: E731
        incremental_run_module.IRR1RuntimeEvidence,
        object(),
    )

    def offline_factory(
        ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        return cast(
            GovernedIncrementalHistoryClient[PendingHistoryLike],
            ScriptedLiveClient(
                ledger,
                xnys_sessions(FROZEN_HISTORY_START, CUTOFF),
                clock,
                inject_failures=False,
            ),
        )

    real_publish_inventory = publish_versioned_raw_inventory

    def interrupt_before_child_activation(
        observed_root: Path,
        manifest_path: Path,
        *,
        raw_path: Path,
        activation_mode: RawInventoryActivationMode,
        vintages: tuple[RawVintageInventoryManifest, ...],
        union: RawUnionInventoryManifest,
        admitted_baseline_report: RawInventoryReport | None = None,
    ) -> PublishedRawInventorySet:
        if len(vintages) == 2:
            child_path = incremental_run_module._manifest_identity_path(
                root / "data/raw/yahoo",
                ManifestKind.CHILD_SNAPSHOT,
                authority.authority.snapshot_id,
            )
            assert child_path.is_file()
            raise KeyboardInterrupt("synthetic interruption before child inventory activation")
        return real_publish_inventory(
            observed_root,
            manifest_path,
            raw_path=raw_path,
            activation_mode=activation_mode,
            vintages=vintages,
            union=union,
            admitted_baseline_report=admitted_baseline_report,
        )

    with monkeypatch.context() as interruption:
        interruption.setattr(
            incremental_run_module,
            "publish_versioned_raw_inventory",
            interrupt_before_child_activation,
        )
        with pytest.raises(KeyboardInterrupt, match="before child inventory activation"):
            incremental_run_module.execute_frozen_ir_r1(
                cast(Settings, object()),
                authority,
                clock=clock,
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
                runtime_collector=runtime_collector,
                client_factory=offline_factory,
                synthetic_execution_permit=permit,
            )

    loaded_before = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_before is not None and len(loaded_before[0]) == 1
    ledger_path = root / "data/raw/yahoo/attempt-ledgers" / RUN_ID
    before_egress = _namespace_snapshot(ledger_path / "egress")
    constructed: list[bool] = []

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("post-child recovery constructed a client")

    recovered = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        runtime_collector=runtime_collector,
        client_factory=forbidden_factory,
        synthetic_execution_permit=permit,
    )
    assert recovered.recovered_without_contact is True
    assert recovered.inventory_status == "PASS"
    assert constructed == []
    assert _namespace_snapshot(ledger_path / "egress") == before_egress
    loaded_after = verification_module.load_versioned_raw_inventory(
        root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_after is not None and len(loaded_after[0]) == 2

    raw_before_completed_reentry = _namespace_snapshot(root / "data/raw/yahoo")
    inventory_before_completed_reentry = _namespace_snapshot(root / "data/manifests/raw-inventory")
    completed_reentry = incremental_run_module.execute_frozen_ir_r1(
        cast(Settings, object()),
        authority,
        clock=clock,
        runtime_collector=runtime_collector,
        client_factory=forbidden_factory,
        synthetic_execution_permit=permit,
    )
    assert completed_reentry == recovered
    assert constructed == []
    assert _namespace_snapshot(root / "data/raw/yahoo") == raw_before_completed_reentry
    assert (
        _namespace_snapshot(root / "data/manifests/raw-inventory")
        == inventory_before_completed_reentry
    )

    foreign = root / "data/raw/yahoo/foreign-after-active-union.bin"
    foreign.write_bytes(b"foreign")
    with pytest.raises(
        ImmutableWriteError,
        match=r"foreign, missing, or unbound|active raw-inventory chain did not verify",
    ):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=runtime_collector,
            client_factory=forbidden_factory,
            synthetic_execution_permit=permit,
        )
    assert constructed == []


def _seed_terminal_recovery_state(
    root: Path,
    authority: ValidatedIRR1Authority,
    recovery_kind: AttemptLedgerRecoveryKind,
    clock: AdvancingClock,
) -> ImmutableAttemptLedger:
    ImmutableManifestStore(root, root / "data/raw/yahoo/manifests").publish(authority.plan)
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    request = authority.plan.requests[0]
    attempt_count = 3 if recovery_kind is AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT else 1
    for _attempt in range(attempt_count):
        reservation = ledger.reserve_adapter(
            symbol=request.symbol,
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for(request.symbol),
            started_at=clock(),
        )
        egress = ledger.reserve_egress(
            reservation,
            endpoint_identity_for(request.symbol),
            clock(),
        )
        if recovery_kind is AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN:
            continue
        disposition = (
            EgressDisposition.CONTACTED
            if recovery_kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE
            else EgressDisposition.NO_CONTACT
        )
        ledger.record_egress_disposition(
            egress,
            disposition,
            recorded_at=clock(),
        )
        outcome = (
            AdapterOutcome.TERMINAL_FAILURE
            if recovery_kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE
            else AdapterOutcome.RETRYABLE_FAILURE
        )
        ledger.record_adapter_outcome(
            reservation,
            outcome,
            detail_code=(
                "CONTACTED_OR_RESERVED_FAILURE"
                if outcome is AdapterOutcome.TERMINAL_FAILURE
                else "PROVIDER_TIMEOUT"
            ),
            recorded_at=clock(),
        )
    if recovery_kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE:
        ledger.summarize(require_complete=False, recorded_at=clock())
    assert ledger.recovery_state().kind is recovery_kind
    return ledger


@pytest.mark.parametrize(
    ("recovery_kind", "message"),
    [
        (
            AttemptLedgerRecoveryKind.SEALED_INCOMPLETE,
            "sealed incomplete lifecycle",
        ),
        (
            AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN,
            "contacted or contact-possible evidence",
        ),
        (
            AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT,
            "proved no contact, but its frozen adapter-attempt scope is exhausted",
        ),
    ],
)
def test_execute_frozen_ir_r1_terminal_recovery_states_never_construct_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    recovery_kind: AttemptLedgerRecoveryKind,
    message: str,
) -> None:
    """Terminal durable states seal or refuse without another possible egress."""
    authority = _validated_authority()
    root = create_governed_root(
        tmp_path / recovery_kind.value.casefold(),
        synthetic_rehearsal=True,
    )
    permit = incremental_run_module._issue_ir_r1_synthetic_execution_permit(
        root,
        authority,
    )
    clock = AdvancingClock()
    ledger = _seed_terminal_recovery_state(root, authority, recovery_kind, clock)
    ledger_path = ledger.base_path
    durable_events_before = (
        _namespace_snapshot(ledger_path / "adapter"),
        _namespace_snapshot(ledger_path / "egress"),
    )
    parent_modes: list[bool] = []
    constructed: list[bool] = []

    monkeypatch.setattr(
        incremental_run_module,
        "_validate_runtime_binding",
        lambda _settings, _authority, _runtime: root,
    )
    monkeypatch.setattr(
        incremental_run_module,
        "load_versioned_raw_inventory",
        lambda *_args, **_kwargs: cast(PublishedRawInventorySet, object()),
    )
    monkeypatch.setattr(
        incremental_run_module,
        "_authenticate_ir_r1_existing_activation",
        lambda *_args, **_kwargs: None,
    )

    def load_parent(
        observed_root: Path,
        *,
        allow_child_evidence: bool,
    ) -> incremental_run_module.LiveParentEvidence:
        assert observed_root == root
        parent_modes.append(allow_child_evidence)
        return cast(incremental_run_module.LiveParentEvidence, SimpleNamespace())

    monkeypatch.setattr(
        incremental_run_module,
        "_load_live_parent_evidence",
        load_parent,
    )

    def forbidden_factory(
        _ledger: ImmutableAttemptLedger,
    ) -> GovernedIncrementalHistoryClient[PendingHistoryLike]:
        constructed.append(True)
        raise AssertionError("terminal recovery constructed a client")

    with pytest.raises(SourceAccessNotAuthorizedError, match=message):
        incremental_run_module.execute_frozen_ir_r1(
            cast(Settings, object()),
            authority,
            clock=clock,
            runtime_collector=lambda _settings, _authority: cast(
                incremental_run_module.IRR1RuntimeEvidence,
                object(),
            ),
            client_factory=forbidden_factory,
            synthetic_execution_permit=permit,
        )

    assert constructed == []
    assert parent_modes == [True]
    durable_events_after = (
        _namespace_snapshot(ledger_path / "adapter"),
        _namespace_snapshot(ledger_path / "egress"),
    )
    assert durable_events_after[0] == durable_events_before[0]
    if recovery_kind is AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN:
        assert all(item in durable_events_after[1] for item in durable_events_before[1])
        added_egress_events = tuple(
            item for item in durable_events_after[1] if item not in durable_events_before[1]
        )
        assert len(added_egress_events) == 1
        added_path, added_kind, added_payload = added_egress_events[0]
        assert added_path == "dispositions/000001.json"
        assert added_kind == "FILE"
        assert b'"disposition":"CONTACT_POSSIBLE"' in added_payload
    else:
        assert durable_events_after[1] == durable_events_before[1]
    reopened = ImmutableAttemptLedger(
        root,
        ledger_path,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
        create_missing_directories=False,
    )
    assert reopened.recovery_state().kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE
    assert not (root / "data/raw/yahoo/responses").exists()


def _live_destination(
    root: Path,
    authority: ValidatedIRR1Authority,
    sessions: tuple[XNYSSession, ...],
    clock: AdvancingClock,
) -> LiveIncrementalRawDestination:
    plan_publication = ImmutableManifestStore(root, root / "data/raw/yahoo/manifests").publish(
        authority.plan
    )
    return LiveIncrementalRawDestination(
        root,
        authority=authority,
        sessions=sessions,
        policy=IncrementalRehearsalPolicy(
            read_timeout_seconds=30.0,
            max_response_bytes=10_000_000,
            max_requests_per_minute=30,
            base_backoff_seconds=0.0,
            max_backoff_seconds=10.0,
            jitter_seconds=0.0,
        ),
        clock=clock,
        parent=cast(_PublishedGraph, object()),
        baseline_inventory=cast(RawVintageInventoryManifest, object()),
        baseline_report=cast(RawInventoryReport, object()),
        attempt_plan_manifest=plan_publication,
    )


def test_live_run_manifest_starts_at_first_adapter_reservation(
    tmp_path: Path,
) -> None:
    """A failed earlier retry cannot disappear behind the first successful source."""
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    destination = _live_destination(root, authority, sessions, clock)
    first_time = clock()
    later_time = clock()
    for ordinal, (request, reserved_at) in enumerate(
        zip(authority.plan.requests[:2], (first_time, later_time), strict=True),
        start=1,
    ):
        destination.prepare_attempt(
            request,
            adapter_reservation=AdapterAttemptReservation(
                reservation_id=f"adapter-attempt-{ordinal:06d}",
                run_id=RUN_ID,
                plan_sha256=authority.plan.content_sha256,
                symbol=request.symbol,
                logical_request_ordinal=ordinal,
                symbol_attempt_ordinal=1,
                adapter_attempt_ordinal=ordinal,
                endpoint_identity=endpoint_identity_for(request.symbol),
                reserved_at=reserved_at,
            ),
        )
    finalized_at = clock()
    source_ids = tuple(
        f"source-{RUN_ID}-{symbol.casefold()}-attempt-1-complete"
        for symbol in CORE_UNIVERSE_SYMBOLS
    )

    manifest = destination._complete_run_manifest(
        source_ids=source_ids,
        snapshot_id=authority.authority.snapshot_id,
        finalized_at=finalized_at,
    )

    assert manifest.started_at == first_time
    assert manifest.started_at < later_time
    assert manifest.command_identity == (
        "IR-R1_COMMAND_SHA256:"
        + hashlib.sha256(authority.authority.command_identity.encode("utf-8")).hexdigest().upper()
    )


def test_truncated_bounded_prefix_is_persisted_and_manifested_invalid(
    tmp_path: Path,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    destination = _live_destination(root, authority, sessions, clock)
    request = authority.plan.requests[0]
    reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=clock(),
    )
    destination.prepare_attempt(request, adapter_reservation=reservation)
    prefix = b"x" * 1_024
    started = clock()
    completed = clock()
    safe_url = endpoint_identity_for(request.symbol)
    pending = ScriptedPending(
        request=request,
        receipt=YahooChartReceipt(
            symbol=request.symbol,
            safe_url=safe_url,
            payload=prefix,
            content_type="",
            content_sha256=hashlib.sha256(prefix).hexdigest().upper(),
            byte_count=len(prefix),
            retrieval_started_at=started,
            retrieval_time=completed,
            status_code=None,
            retry_after_seconds=None,
            body_truncated=True,
        ),
        page=ProviderPage(
            cursor=None,
            next_cursor=None,
            payload=b"{}",
            content_type="application/json",
            request_identity=safe_url,
            final_url=safe_url,
            retrieval_started_at=started,
            retrieval_time=completed,
            complete=True,
        ),
    )

    with pytest.raises(SourceResponseError, match="metadata is invalid"):
        destination.publish_instrument(
            request,
            pending,
            adapter_reservation=reservation,
        )

    assert len(destination._response_attempts) == 1
    evidence = destination._response_attempts[0]
    assert evidence.stored_raw.path.read_bytes() == prefix
    assert evidence.stored_raw.path.suffix == ".json"
    assert evidence.source_model.status is SourceManifestStatus.INVALID
    assert evidence.source_model.source_schema_version == (
        "yahoo.finance.http_response.truncated_prefix"
    )
    assert "BOUNDED_PREFIX_TRUNCATED" in evidence.source_model.retention_constraints
    assert evidence.successful_publication is None


def test_truncated_timeout_prefix_is_persisted_and_manifested_partial(
    tmp_path: Path,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    destination = _live_destination(root, authority, sessions, clock)
    request = authority.plan.requests[0]
    reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=clock(),
    )
    destination.prepare_attempt(request, adapter_reservation=reservation)
    prefix = b'{"chart":{"result":['
    started = clock()
    completed = clock()
    safe_url = endpoint_identity_for(request.symbol)
    pending = ScriptedPending(
        request=request,
        receipt=YahooChartReceipt(
            symbol=request.symbol,
            safe_url=safe_url,
            payload=prefix,
            content_type="",
            content_sha256=hashlib.sha256(prefix).hexdigest().upper(),
            byte_count=len(prefix),
            retrieval_started_at=started,
            retrieval_time=completed,
            status_code=None,
            retry_after_seconds=None,
            body_truncated=True,
        ),
        page=ProviderPage(
            cursor=None,
            next_cursor=None,
            payload=b"{}",
            content_type="application/json",
            request_identity=safe_url,
            final_url=safe_url,
            retrieval_started_at=started,
            retrieval_time=completed,
            complete=True,
        ),
        failure_kind=ProviderFailureKind.TIMEOUT,
    )

    with pytest.raises(ProviderRequestFailure) as raised:
        destination.publish_instrument(
            request,
            pending,
            adapter_reservation=reservation,
        )

    assert raised.value.kind is ProviderFailureKind.TIMEOUT
    assert len(destination._response_attempts) == 1
    evidence = destination._response_attempts[0]
    assert evidence.stored_raw.path.read_bytes() == prefix
    assert evidence.source_model.status is SourceManifestStatus.PARTIAL
    assert evidence.source_model.source_schema_version == (
        "yahoo.finance.http_response.truncated_prefix"
    )
    assert "BOUNDED_PREFIX_TRUNCATED" in evidence.source_model.retention_constraints
    assert evidence.successful_publication is None


def test_transport_cancellation_after_prefix_is_durable_before_reraise(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    destination = _live_destination(root, authority, sessions, clock)
    request = authority.plan.requests[0]
    reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=clock(),
    )
    destination.prepare_attempt(request, adapter_reservation=reservation)
    prefix = b'{"chart":{"result":[{"meta":'

    def cancel_after_prefix(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> object:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(prefix) == len(prefix)
        raise KeyboardInterrupt("synthetic cancellation after provider bytes")

    class CancellingTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> object:
            eastern = ZoneInfo("America/New_York")
            params = {
                "period1": int(
                    datetime.combine(
                        request.start,
                        datetime.min.time(),
                        tzinfo=eastern,
                    ).timestamp()
                ),
                "period2": int(
                    datetime.combine(
                        request.end,
                        datetime.min.time(),
                        tzinfo=eastern,
                    ).timestamp()
                ),
                "interval": "1d",
                "includePrePost": False,
                "events": "div,splits,capitalGains",
            }
            return self.session.get(
                endpoint_identity_for(request.symbol),
                params=params,
                timeout=kwargs["timeout"],
            )

    monkeypatch.setattr(
        cast(Any, yfinance_live_module).CurlSession,
        "request",
        cancel_after_prefix,
    )
    monkeypatch.setattr(cast(Any, yfinance_live_module).yf, "Ticker", CancellingTicker)
    monkeypatch.setattr(yfinance_live_module, "_clear_yfinance_response_cache", lambda: None)
    client = YFinanceLiveClient(
        LiveYFinanceClientConfig(root=root, cache_path=None),
        attempt_ledger=ledger,
        utc_now=clock,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch_governed(request, reservation)
        assert pending.receipt.payload == prefix
        assert pending.receipt.body_truncated is True

        with pytest.raises(KeyboardInterrupt, match="cancellation after provider bytes"):
            destination.publish_instrument(
                request,
                pending,
                adapter_reservation=reservation,
            )
    finally:
        client.close()

    assert len(destination._response_attempts) == 1
    evidence = destination._response_attempts[0]
    assert evidence.stored_raw.path.read_bytes() == prefix
    assert evidence.source_model.status is SourceManifestStatus.FAILED
    assert evidence.source_model.source_schema_version == (
        "yahoo.finance.http_response.truncated_prefix"
    )
    assert "BOUNDED_PREFIX_TRUNCATED" in evidence.source_model.retention_constraints
    assert evidence.successful_publication is None


def test_post_response_clock_failure_is_manifested_before_reraise(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every fallible client step after contact stays behind raw/source evidence."""
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    destination = _live_destination(root, authority, sessions, clock)
    request = authority.plan.requests[0]
    reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=clock(),
    )
    destination.prepare_attempt(request, adapter_reservation=reservation)
    raw_payload = b'{"chart":{"post_response_clock":"must_be_durable"}}'

    def return_response(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> object:
        del method
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(raw_payload) == len(raw_payload)
        return SimpleNamespace(
            content=b"",
            status_code=200,
            url=url,
            headers={"Content-Type": "application/json"},
        )

    client: YFinanceLiveClient

    class ClockFailingTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> object:
            eastern = ZoneInfo("America/New_York")
            params = {
                "period1": int(
                    datetime.combine(
                        request.start,
                        datetime.min.time(),
                        tzinfo=eastern,
                    ).timestamp()
                ),
                "period2": int(
                    datetime.combine(
                        request.end,
                        datetime.min.time(),
                        tzinfo=eastern,
                    ).timestamp()
                ),
                "interval": "1d",
                "includePrePost": False,
                "events": "div,splits,capitalGains",
            }
            self.session.get(
                endpoint_identity_for(request.symbol),
                params=params,
                timeout=kwargs["timeout"],
            )

            def fail_after_response() -> datetime:
                raise RuntimeError("SECRET_POST_RESPONSE_CLOCK_FAILURE")

            client._utc_now = fail_after_response
            return object()

    monkeypatch.setattr(cast(Any, yfinance_live_module).CurlSession, "request", return_response)
    monkeypatch.setattr(cast(Any, yfinance_live_module).yf, "Ticker", ClockFailingTicker)
    monkeypatch.setattr(yfinance_live_module, "_clear_yfinance_response_cache", lambda: None)
    client = YFinanceLiveClient(
        LiveYFinanceClientConfig(root=root, cache_path=None),
        attempt_ledger=ledger,
        utc_now=clock,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch_governed(request, reservation)
        assert client._session.borrow_history_response() is not None
        with pytest.raises(SourceRequestError, match="clock is invalid") as raised:
            destination.publish_instrument(
                request,
                pending,
                adapter_reservation=reservation,
            )
        assert "SECRET_POST_RESPONSE_CLOCK_FAILURE" not in str(raised.value)
        assert client._session.borrow_history_response() is None
    finally:
        client.close()

    assert len(destination._response_attempts) == 1
    evidence = destination._response_attempts[0]
    assert evidence.stored_raw.path.read_bytes() == raw_payload
    assert evidence.source_model.status is SourceManifestStatus.FAILED
    assert evidence.source_manifest.path.is_file()
    assert evidence.successful_publication is None


def test_every_returned_response_is_preserved_and_status_reconciles_to_ledger(
    tmp_path: Path,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/raw/yahoo/attempt-ledgers" / RUN_ID,
        run_id=RUN_ID,
        plan_sha256=authority.plan.content_sha256,
    )
    client = ScriptedLiveClient(ledger, sessions, clock)
    destination = _live_destination(root, authority, sessions, clock)
    delays: list[float] = []

    with pytest.raises(ProviderRequestFailure) as raised:
        run_authorized_incremental_acquisition(
            authority,
            client=cast(
                GovernedIncrementalHistoryClient[PendingHistoryLike],
                client,
            ),
            destination=destination,
            ledger=ledger,
            clock=clock,
            sleep=delays.append,
            jitter_fraction=lambda: 0.0,
        )

    assert raised.value.kind is ProviderFailureKind.UNAUTHORIZED
    assert delays == [2.0, 0.0, 0.0]
    assert client.calls == [
        ("XLK", 1),
        ("XLK", 2),
        ("XLK", 3),
        ("XLF", 1),
        ("XLF", 2),
    ]
    assert [item.source_model.status for item in destination._response_attempts] == [
        SourceManifestStatus.PARTIAL,
        SourceManifestStatus.PARTIAL,
        SourceManifestStatus.COMPLETE,
        SourceManifestStatus.INVALID,
        SourceManifestStatus.FAILED,
    ]
    assert [item.stored_raw.path.read_bytes() for item in destination._response_attempts] == (
        client.payloads
    )
    assert all(item.source_manifest.path.is_file() for item in destination._response_attempts)
    assert destination._response_attempts[3].stored_raw.path.suffix == ".json"
    assert destination._response_attempts[3].source_model.source_schema_version == (
        "yahoo.finance.http_response.raw"
    )
    attempts = ledger.verified_adapter_attempts(require_complete=False)
    assert [item.outcome.outcome for item in attempts] == [
        AdapterOutcome.RETRYABLE_FAILURE,
        AdapterOutcome.RETRYABLE_FAILURE,
        AdapterOutcome.SUCCEEDED,
        AdapterOutcome.RETRYABLE_FAILURE,
        AdapterOutcome.TERMINAL_FAILURE,
    ]
    assert all(
        item.egress_disposition is not None
        and item.egress_disposition.disposition is EgressDisposition.CONTACTED
        for item in attempts
    )
    request_manifests = tuple(
        YFinanceRequestManifest.model_validate_json(publication.path.read_bytes())
        for publication in destination._requests.values()
    )
    ImmutableManifestStore._reconcile_child_source_attempts(
        cast(ChildSnapshotManifest, SimpleNamespace(run_id=RUN_ID)),
        request_manifests,
        tuple(item.source_model for item in destination._response_attempts),
        attempts,
        acquisition_mode=authority.plan.mode,
    )
    with pytest.raises(ImmutableWriteError, match="lacks immutable source evidence"):
        ImmutableManifestStore._reconcile_child_source_attempts(
            cast(ChildSnapshotManifest, SimpleNamespace(run_id=RUN_ID)),
            request_manifests,
            tuple(item.source_model for item in destination._response_attempts[1:]),
            attempts,
            acquisition_mode=authority.plan.mode,
        )


def test_raw_content_address_is_independent_of_response_content_type(
    tmp_path: Path,
) -> None:
    authority = _validated_authority()
    root = create_governed_root(tmp_path / "project")
    sessions = xnys_sessions(CUTOFF, CUTOFF)
    clock = AdvancingClock()
    destination = _live_destination(root, authority, sessions, clock)
    request = authority.plan.requests[0]
    raw, aligned = _fixture_documents(request.symbol, sessions)
    safe_url = endpoint_identity_for(request.symbol)

    def pending(content_type: str) -> ScriptedPending:
        started = clock()
        completed = clock()
        return ScriptedPending(
            request=request,
            receipt=YahooChartReceipt(
                symbol=request.symbol,
                safe_url=safe_url,
                payload=raw,
                content_type=content_type,
                content_sha256=hashlib.sha256(raw).hexdigest().upper(),
                byte_count=len(raw),
                retrieval_started_at=started,
                retrieval_time=completed,
                status_code=200,
                retry_after_seconds=None,
            ),
            page=ProviderPage(
                cursor=None,
                next_cursor=None,
                payload=aligned,
                content_type="application/json",
                request_identity=safe_url,
                final_url=safe_url,
                retrieval_started_at=started,
                retrieval_time=completed,
                complete=True,
            ),
        )

    _first_receipt, first = destination._receipt_before_alignment(
        request, pending("application/json")
    )
    _second_receipt, second = destination._receipt_before_alignment(request, pending("text/html"))

    assert first.path == second.path
    assert first.path.suffix == ".json"
    assert first.created is True
    assert second.created is False
    assert first.content_sha256 == second.content_sha256
