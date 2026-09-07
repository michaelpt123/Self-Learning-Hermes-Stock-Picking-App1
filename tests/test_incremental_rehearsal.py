"""End-to-end, no-network proof for the IR-I1 incremental rehearsal."""

from __future__ import annotations

import json
import os
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Never, cast

import pytest
from typer.testing import CliRunner

import mrie.cli as cli_module
import mrie.sources.incremental_rehearsal as rehearsal_module
import mrie.sources.verification as verification_module
from mrie.cli import app
from mrie.errors import (
    GovernedFileError,
    ImmutableWriteError,
    PathContainmentError,
    SilverEvidenceError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceResponseError,
)
from mrie.paths import governed_lexical_path
from mrie.settings import load_settings
from mrie.silver.reader import load_raw_snapshot, manifest_identity_path
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    AdapterOutcome,
    EgressDisposition,
    EgressDispositionRecord,
    EgressReservation,
    ImmutableAttemptLedger,
    endpoint_identity_for,
)
from mrie.sources.calendar import TradingCalendarError, xnys_sessions
from mrie.sources.incremental_acquisition import (
    IncrementalAcquisitionMode,
    IncrementalAcquisitionPlan,
    build_incremental_plan,
)
from mrie.sources.incremental_rehearsal import (
    FROZEN_HISTORY_START,
    FROZEN_PARENT_CUTOFF,
    FROZEN_PARENT_SESSION_COUNT,
    IncrementalRawDestination,
    IncrementalRehearsalPolicy,
    InstrumentPublication,
    SyntheticNoContactClient,
    SyntheticPendingHistory,
    render_incremental_rehearsal,
    run_incremental_vintage,
)
from mrie.sources.manifests import (
    ImmutableManifestStore,
    QualityManifest,
    RunManifest,
    YFinanceRequestManifest,
    canonical_manifest_bytes,
)
from mrie.sources.models import HistoryRequest, ProviderPage
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.verification import (
    RawInventoryFileIdentity,
    load_versioned_raw_inventory,
    verify_current_raw_inventory,
)
from tests.support import create_governed_root

RUNNER = CliRunner()
CUTOFF = date(2026, 9, 4)


def _governed_root(tmp_path: Path) -> Path:
    root = create_governed_root(tmp_path / "project")
    (root / "requirements.lock").write_bytes(b"synthetic rehearsal lock\n")
    return root


def _bare_destination(
    root: Path,
    *,
    recovered_publications: tuple[InstrumentPublication, ...] = (),
) -> IncrementalRawDestination:
    return IncrementalRawDestination(
        root,
        run_id="ir-i1-boundary-proof",
        sessions=xnys_sessions(CUTOFF, CUTOFF),
        policy=IncrementalRehearsalPolicy(),
        clock=rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC)),
        dependency_lock_sha256="A" * 64,
        configuration_fingerprint="B" * 64,
        command_identity="synthetic boundary proof",
        recovered_publications=recovered_publications,
    )


def test_direct_rehearsal_extends_frozen_parent_and_publishes_loadable_child(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    result = run_incremental_vintage(
        mode="REHEARSE",
        root=root,
        cutoff=CUTOFF,
        run_id="ir-i1-direct-20260904",
        destination="direct-proof",
    )

    assert result.first_session == FROZEN_HISTORY_START
    assert result.parent_session_count_per_symbol == FROZEN_PARENT_SESSION_COUNT
    assert result.session_count_per_symbol > result.parent_session_count_per_symbol
    assert result.added_session_count_per_symbol == (
        result.session_count_per_symbol - result.parent_session_count_per_symbol
    )
    assert result.instrument_count == 19
    assert result.total_record_count == 19 * result.session_count_per_symbol
    assert result.adapter_attempt_count == 19
    assert result.egress_reservation_count == 19
    assert result.no_contact_count == 19
    assert result.contacted_count == 0
    assert result.contact_possible_count == 0
    assert result.authority_consumed is False
    assert result.exact_repeat_payload_count == 0
    assert result.inventory_status == "PASS"
    assert not (root / "data/raw").exists()

    loaded_inventory = load_versioned_raw_inventory(
        result.destination_root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_inventory is not None
    vintages, union = loaded_inventory
    assert len(vintages) == 2
    assert {vintage.snapshot_id for vintage in vintages} == {
        result.parent_snapshot_id,
        result.child_snapshot_id,
    }
    assert union.union_inventory_id == result.raw_union_inventory_id
    report = verify_current_raw_inventory(
        result.destination_root,
        Path("data/raw/yahoo"),
    )
    assert report.status == "PASS"

    child = load_raw_snapshot(
        result.destination_root,
        Path("data/raw/yahoo"),
        result.child_snapshot_id,
    )
    assert len(child.instruments) == 19
    assert len(child.session_dates) == result.session_count_per_symbol
    assert child.session_dates[0] == FROZEN_HISTORY_START
    assert child.session_dates[-1] == CUTOFF
    parent = load_raw_snapshot(
        result.destination_root,
        Path("data/raw/yahoo"),
        result.parent_snapshot_id,
    )
    assert len(parent.session_dates) == FROZEN_PARENT_SESSION_COUNT
    assert parent.session_dates[-1] == FROZEN_PARENT_CUTOFF

    public_json = result.to_json()
    assert str(root) not in public_json
    assert "query2.finance.yahoo.com" not in public_json
    assert "AUTHORITY_NOT_CONSUMED" in public_json
    rendered = render_incremental_rehearsal(result)
    assert "400 parent sessions" in rendered
    assert "NO_CONTACT: 19" in rendered

    child_path = manifest_identity_path(
        result.destination_root / "data/raw/yahoo",
        "child-snapshots",
        result.child_snapshot_id,
    )
    child_bytes = child_path.read_bytes()
    ledger_root = result.destination_root / "data/raw/yahoo/attempt-ledgers/ir-i1-direct-20260904"
    ledger_before = {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    }
    active_path = result.destination_root / "data/manifests/raw-inventory/active.json"
    active_bytes = active_path.read_bytes()

    def forbidden_client(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("completed recovery constructed a client")

    monkeypatch.setattr(rehearsal_module, "SyntheticNoContactClient", forbidden_client)
    resumed = run_incremental_vintage(
        mode="REHEARSE",
        root=root,
        cutoff=CUTOFF,
        run_id="ir-i1-direct-20260904",
        destination="direct-proof",
    )
    assert resumed.as_dict() == result.as_dict()
    assert child_path.read_bytes() == child_bytes
    assert active_path.read_bytes() == active_bytes
    assert {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    } == ledger_before


def test_child_rehearsal_preserves_precontact_and_raw_before_alignment_order(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    run_id = "ir-i1-sequence-proof"
    events: list[str] = []
    child_started = False
    original_reserve_adapter = ImmutableAttemptLedger.reserve_adapter
    original_prepare = IncrementalRawDestination.prepare_attempt
    original_reserve_egress = ImmutableAttemptLedger.reserve_egress
    original_disposition = ImmutableAttemptLedger.record_egress_disposition
    original_write = ImmutablePayloadStore.write
    original_alignment = SyntheticPendingHistory.to_provider_page

    def reserve_adapter(
        ledger: ImmutableAttemptLedger,
        *,
        symbol: str,
        logical_request_ordinal: int,
        endpoint_identity: str,
        started_at: datetime,
    ) -> AdapterAttemptReservation:
        nonlocal child_started
        reservation = original_reserve_adapter(
            ledger,
            symbol=symbol,
            logical_request_ordinal=logical_request_ordinal,
            endpoint_identity=endpoint_identity,
            started_at=started_at,
        )
        if ledger.run_id == run_id and symbol == "XLK":
            child_started = True
            events.append("adapter-reservation")
        return reservation

    def prepare_attempt(
        destination: IncrementalRawDestination,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        original_prepare(
            destination,
            request,
            adapter_reservation=adapter_reservation,
        )
        if adapter_reservation.run_id == run_id and request.symbol == "XLK":
            events.append("request-manifest")

    def reserve_egress(
        ledger: ImmutableAttemptLedger,
        adapter_reservation: AdapterAttemptReservation,
        safe_url: str,
        reserved_at: datetime,
    ) -> EgressReservation:
        reservation = original_reserve_egress(
            ledger,
            adapter_reservation,
            safe_url,
            reserved_at,
        )
        if adapter_reservation.run_id == run_id and adapter_reservation.symbol == "XLK":
            events.append("egress-reservation")
        return reservation

    def record_disposition(
        ledger: ImmutableAttemptLedger,
        reservation: EgressReservation,
        disposition: EgressDisposition,
        *,
        recorded_at: datetime,
    ) -> EgressDispositionRecord:
        record = original_disposition(
            ledger,
            reservation,
            disposition,
            recorded_at=recorded_at,
        )
        if record.run_id == run_id and reservation.symbol == "XLK":
            events.append("no-contact-disposition")
        return record

    def write_payload(
        store: ImmutablePayloadStore,
        payload: bytes,
        *,
        suffix: str = ".json",
    ) -> StoredPayload:
        stored = original_write(store, payload, suffix=suffix)
        if child_started and "raw-payload" not in events:
            events.append("raw-payload")
        return stored

    def align(pending: SyntheticPendingHistory) -> ProviderPage:
        page = original_alignment(pending)
        if child_started and "alignment" not in events:
            events.append("alignment")
        return page

    monkeypatch.setattr(ImmutableAttemptLedger, "reserve_adapter", reserve_adapter)
    monkeypatch.setattr(IncrementalRawDestination, "prepare_attempt", prepare_attempt)
    monkeypatch.setattr(ImmutableAttemptLedger, "reserve_egress", reserve_egress)
    monkeypatch.setattr(
        ImmutableAttemptLedger,
        "record_egress_disposition",
        record_disposition,
    )
    monkeypatch.setattr(ImmutablePayloadStore, "write", write_payload)
    monkeypatch.setattr(SyntheticPendingHistory, "to_provider_page", align)

    result = run_incremental_vintage(
        mode="REHEARSE",
        root=root,
        cutoff=CUTOFF,
        run_id=run_id,
        destination="sequence-proof",
    )

    assert result.inventory_status == "PASS"
    assert events[:6] == [
        "adapter-reservation",
        "request-manifest",
        "egress-reservation",
        "no-contact-disposition",
        "raw-payload",
        "alignment",
    ]


def test_foreign_raw_file_after_child_publish_blocks_inventory_activation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    real_publish = ImmutableManifestStore.publish_child_snapshot_last

    def publish_then_inject_foreign(
        store: ImmutableManifestStore,
        *args: object,
        **kwargs: object,
    ) -> object:
        published = real_publish(store, *args, **kwargs)  # type: ignore[arg-type]
        raw_store = cast(ImmutablePayloadStore, kwargs["raw_store"])
        foreign = raw_store.base_path.parent / "foreign-concurrent-evidence.bin"
        foreign.write_bytes(b"must never be admitted\n")
        return published

    monkeypatch.setattr(
        ImmutableManifestStore,
        "publish_child_snapshot_last",
        publish_then_inject_foreign,
    )
    destination = "foreign-file-proof"
    with pytest.raises(ImmutableWriteError, match="foreign, missing, or changed"):
        run_incremental_vintage(
            mode="REHEARSE",
            root=root,
            cutoff=CUTOFF,
            run_id="ir-i1-foreign-file-proof",
            destination=destination,
        )

    rehearsal_root = root / "data/synthetic/incremental-rehearsal" / destination
    active_path = rehearsal_root / "data/manifests/raw-inventory/active.json"
    assert active_path.exists()
    assert not (rehearsal_root / "data/manifests/raw-inventory/activations/000002.json").exists()
    loaded_inventory = load_versioned_raw_inventory(
        rehearsal_root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_inventory is not None
    assert len(loaded_inventory[0]) == 1


def test_hard_linked_child_artifact_blocks_inventory_activation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    real_publish = ImmutableManifestStore.publish_child_snapshot_last

    def publish_then_link_outside_raw(
        store: ImmutableManifestStore,
        *args: object,
        **kwargs: object,
    ) -> object:
        published = real_publish(store, *args, **kwargs)  # type: ignore[arg-type]
        raw_store = cast(ImmutablePayloadStore, kwargs["raw_store"])
        os.link(
            published.path,
            raw_store.governed_root / "hard-link-outside-raw.json",
        )
        return published

    monkeypatch.setattr(
        ImmutableManifestStore,
        "publish_child_snapshot_last",
        publish_then_link_outside_raw,
    )
    destination = "hard-link-proof"
    with pytest.raises(ImmutableWriteError, match="unique file identity"):
        run_incremental_vintage(
            mode="REHEARSE",
            root=root,
            cutoff=CUTOFF,
            run_id="ir-i1-hard-link-proof",
            destination=destination,
        )

    rehearsal_root = root / "data/synthetic/incremental-rehearsal" / destination
    active_path = rehearsal_root / "data/manifests/raw-inventory/active.json"
    assert active_path.exists()
    assert not (rehearsal_root / "data/manifests/raw-inventory/activations/000002.json").exists()
    loaded_inventory = load_versioned_raw_inventory(
        rehearsal_root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_inventory is not None
    assert len(loaded_inventory[0]) == 1


def test_cli_rehearsal_is_json_stable_and_does_not_inspect_live_raw(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    settings = load_settings(root=root, environment={}, expected_root=None)
    calls: list[bool] = []

    def isolated_settings(*, inspect_source_storage: bool = True) -> object:
        calls.append(inspect_source_storage)
        return settings

    monkeypatch.setattr(cli_module, "load_settings", isolated_settings)
    result = RUNNER.invoke(
        app,
        [
            "source",
            "acquire-vintage",
            "--mode",
            "REHEARSE",
            "--cutoff",
            CUTOFF.isoformat(),
            "--run-id",
            "ir-i1-cli-20260904",
            "--destination",
            "cli-proof",
            "--json",
        ],
    )

    assert result.exit_code == 0, result.output
    assert calls == [False]
    payload = json.loads(result.output)
    assert payload["inventory_status"] == "PASS"
    assert payload["parent_session_count_per_symbol"] == 400
    assert payload["added_session_count_per_symbol"] > 0
    assert payload["no_contact_count"] == 19
    assert payload["authority_state"] == "AUTHORITY_NOT_CONSUMED"
    assert str(root) not in result.output
    assert not (root / "data/raw").exists()


def test_cli_reentry_finalizes_sealed_orphan_without_constructing_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    settings = load_settings(root=root, environment={}, expected_root=None)
    settings_calls: list[bool] = []

    def isolated_settings(*, inspect_source_storage: bool = True) -> object:
        settings_calls.append(inspect_source_storage)
        return settings

    def fail_after_child(*args: object, **kwargs: object) -> object:
        vintages = kwargs["vintages"]
        if len(vintages) > 1:  # type: ignore[arg-type]
            raise RuntimeError("injected CLI after-child failure")
        return real_activation(*args, **kwargs)  # type: ignore[arg-type]

    arguments = [
        "source",
        "acquire-vintage",
        "--mode",
        "REHEARSE",
        "--cutoff",
        CUTOFF.isoformat(),
        "--run-id",
        "ir-i1-cli-recover",
        "--destination",
        "cli-recover",
        "--json",
    ]
    real_activation = verification_module.publish_versioned_raw_inventory
    monkeypatch.setattr(cli_module, "load_settings", isolated_settings)
    monkeypatch.setattr(
        rehearsal_module,
        "publish_versioned_raw_inventory",
        fail_after_child,
    )
    failed = RUNNER.invoke(app, arguments)
    assert failed.exit_code == 1
    assert isinstance(failed.exception, RuntimeError)

    rehearsal_root = root / "data/synthetic/incremental-rehearsal/cli-recover"
    ledger_root = rehearsal_root / "data/raw/yahoo/attempt-ledgers/ir-i1-cli-recover"
    ledger_before = {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    }
    assert "summary.json" in ledger_before

    def forbidden_client(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("CLI sealed recovery constructed a client")

    monkeypatch.setattr(
        rehearsal_module,
        "publish_versioned_raw_inventory",
        real_activation,
    )
    monkeypatch.setattr(rehearsal_module, "SyntheticNoContactClient", forbidden_client)
    resumed = RUNNER.invoke(app, arguments)

    assert resumed.exit_code == 0, resumed.output
    assert settings_calls == [False, False]
    assert json.loads(resumed.output)["inventory_status"] == "PASS"
    assert {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    } == ledger_before


def test_run_mode_refuses_before_settings_root_destination_or_client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    missing_root = tmp_path / "does-not-exist"
    with pytest.raises(SourceAccessNotAuthorizedError, match="REHEARSE only"):
        run_incremental_vintage(
            mode="RUN",
            root=missing_root,
            cutoff=date(1900, 1, 1),
            run_id="invalid run identity",
            destination="../escape",
        )
    assert not missing_root.exists()

    settings_called = False

    def forbidden_settings(*, inspect_source_storage: bool = True) -> object:
        nonlocal settings_called
        settings_called = True
        raise AssertionError("RUN reached settings")

    monkeypatch.setattr(cli_module, "load_settings", forbidden_settings)
    cli_result = RUNNER.invoke(
        app,
        [
            "source",
            "acquire-vintage",
            "--mode",
            "RUN",
            "--cutoff",
            "invalid",
            "--run-id",
            "invalid",
            "--destination",
            "../escape",
        ],
    )
    assert cli_result.exit_code == 2
    assert settings_called is False
    assert "source-only launcher" in cli_result.output


@pytest.mark.parametrize(
    "failure_stage",
    (
        "after-seal",
        "after-quality",
        "after-run",
        "after-child",
        "after-inventory",
        "after-active",
        "after-post-active-verification",
        "after-completion",
    ),
)
def test_sealed_run_resumes_each_finalization_stage_without_new_client_or_events(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    failure_stage: str,
) -> None:
    root = _governed_root(tmp_path)
    run_id = f"ir-i1-recover-{failure_stage}"
    destination_name = f"recover-{failure_stage}"
    real_complete = IncrementalRawDestination.publish_complete
    real_manifest_publish = ImmutableManifestStore.publish
    real_inventory_publish = verification_module.publish_versioned_raw_inventory
    real_publish_exact = verification_module._publish_exact_bytes
    real_post_active_verify = verification_module.verify_versioned_raw_inventory

    def fail_after_seal(*_args: object, **_kwargs: object) -> str:
        raise RuntimeError("injected after-seal failure")

    def publish_then_fail(
        store: ImmutableManifestStore,
        manifest: object,
    ) -> object:
        published = real_manifest_publish(store, manifest)  # type: ignore[arg-type]
        if (
            failure_stage == "after-quality"
            and type(manifest) is QualityManifest
            and manifest.run_id == run_id
        ) or (
            failure_stage == "after-run"
            and type(manifest) is RunManifest
            and manifest.run_id == run_id
        ):
            raise RuntimeError(f"injected {failure_stage} failure")
        return published

    def fail_after_child(*args: object, **kwargs: object) -> object:
        vintages = kwargs["vintages"]
        if len(vintages) > 1:  # type: ignore[arg-type]
            raise RuntimeError("injected after-child failure")
        return real_inventory_publish(*args, **kwargs)  # type: ignore[arg-type]

    def publish_inventory_then_maybe_fail(
        path: Path,
        payload: bytes,
        governed_root: Path,
    ) -> None:
        if failure_stage == "after-inventory" and path.name == "000002.json":
            raise RuntimeError("injected after-inventory failure")
        real_publish_exact(path, payload, governed_root)
        if failure_stage == "after-active" and path.name == "000002.json":
            raise RuntimeError("injected after-active failure")

    def verify_then_fail(*args: object, **kwargs: object) -> object:
        real_post_active_verify(*args, **kwargs)  # type: ignore[arg-type]
        raise RuntimeError("injected after-post-active-verification failure")

    def complete_then_fail(*args: object, **kwargs: object) -> str:
        real_complete(*args, **kwargs)  # type: ignore[arg-type]
        raise RuntimeError("injected after-completion failure")

    with monkeypatch.context() as failure_patch:
        if failure_stage == "after-seal":
            failure_patch.setattr(
                IncrementalRawDestination,
                "publish_complete",
                fail_after_seal,
            )
        elif failure_stage in {"after-quality", "after-run"}:
            failure_patch.setattr(ImmutableManifestStore, "publish", publish_then_fail)
        elif failure_stage == "after-child":
            failure_patch.setattr(
                rehearsal_module,
                "publish_versioned_raw_inventory",
                fail_after_child,
            )
        elif failure_stage in {"after-inventory", "after-active"}:
            failure_patch.setattr(
                verification_module,
                "_publish_exact_bytes",
                publish_inventory_then_maybe_fail,
            )
        elif failure_stage == "after-post-active-verification":
            failure_patch.setattr(
                rehearsal_module,
                "verify_versioned_raw_inventory",
                verify_then_fail,
            )
        else:
            failure_patch.setattr(
                IncrementalRawDestination,
                "publish_complete",
                complete_then_fail,
            )
        with pytest.raises(RuntimeError, match=f"injected {failure_stage} failure"):
            run_incremental_vintage(
                mode="REHEARSE",
                root=root,
                cutoff=CUTOFF,
                run_id=run_id,
                destination=destination_name,
            )

    rehearsal_root = root / "data/synthetic/incremental-rehearsal" / destination_name
    ledger_root = rehearsal_root / "data/raw/yahoo/attempt-ledgers" / run_id
    ledger_before = {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    }
    assert "summary.json" in ledger_before
    active_path = rehearsal_root / "data/manifests/raw-inventory/active.json"
    assert active_path.exists()
    child_active = failure_stage in {
        "after-active",
        "after-post-active-verification",
        "after-completion",
    }
    loaded_inventory = load_versioned_raw_inventory(
        rehearsal_root,
        Path("data/manifests/raw-inventory"),
    )
    assert loaded_inventory is not None
    active_vintages, _active_union = loaded_inventory
    assert (len(active_vintages) == 2) is child_active
    child_snapshot_id = f"snapshot-{run_id}"
    child_path = manifest_identity_path(
        rehearsal_root / "data/raw/yahoo",
        "child-snapshots",
        child_snapshot_id,
    )
    if child_path.exists() and not child_active:
        with pytest.raises(
            SilverEvidenceError,
            match="not hash-bound by the active inventory",
        ):
            load_raw_snapshot(rehearsal_root, Path("data/raw/yahoo"), child_snapshot_id)

    def forbidden_client(*_args: object, **_kwargs: object) -> object:
        raise AssertionError("sealed recovery constructed a client")

    monkeypatch.setattr(rehearsal_module, "SyntheticNoContactClient", forbidden_client)
    result = run_incremental_vintage(
        mode="REHEARSE",
        root=root,
        cutoff=CUTOFF,
        run_id=run_id,
        destination=destination_name,
    )

    ledger_after = {
        path.relative_to(ledger_root).as_posix(): path.read_bytes()
        for path in sorted(ledger_root.rglob("*.json"))
    }
    assert ledger_after == ledger_before
    assert result.adapter_attempt_count == 19
    assert result.egress_reservation_count == 19
    assert result.no_contact_count == 19
    assert result.exact_repeat_payload_count == 0
    assert result.inventory_status == "PASS"
    loaded = load_raw_snapshot(rehearsal_root, Path("data/raw/yahoo"), child_snapshot_id)
    assert len(loaded.instruments) == 19
    assert len(loaded.session_dates) > 400


@pytest.mark.parametrize(
    "overrides",
    [
        {"read_timeout_seconds": 1},
        {"read_timeout_seconds": 0.0},
        {"max_response_bytes": 1_023},
        {"max_requests_per_minute": 0},
    ],
)
def test_rehearsal_policy_rejects_invalid_source_limits(overrides: dict[str, object]) -> None:
    with pytest.raises(SourceConfigurationError, match="source limits are invalid"):
        IncrementalRehearsalPolicy(**cast(Any, overrides))


def test_rehearsal_policy_normalizes_invalid_retry_limits() -> None:
    with pytest.raises(SourceConfigurationError, match="retry limits are invalid"):
        IncrementalRehearsalPolicy(base_backoff_seconds=-1.0)


def test_synthetic_timestamp_requires_an_aware_datetime() -> None:
    with pytest.raises(SourceResponseError, match="timestamp is invalid"):
        rehearsal_module._utc(datetime(2026, 9, 7, 12, 0), label="test")
    with pytest.raises(SourceResponseError, match="timestamp is invalid"):
        rehearsal_module._utc(cast(datetime, object()), label="test")


def test_payload_deduplication_rejects_same_path_with_changed_identity(tmp_path: Path) -> None:
    path = tmp_path / "payload.json"
    first_payload = StoredPayload(path, "A" * 64, 1, created=False)
    second_payload = StoredPayload(path, "B" * 64, 1, created=False)
    publication = InstrumentPublication(
        symbol="XLK",
        requested_at=datetime(2026, 9, 7, 12, 0, tzinfo=UTC),
        request_manifest=cast(Any, object()),
        source_manifest=cast(Any, object()),
        source_model=cast(Any, object()),
        stored_raw=first_payload,
        partition=cast(Any, object()),
        record_count=1,
    )
    changed = replace(publication, symbol="XLF", stored_raw=second_payload)

    with pytest.raises(ImmutableWriteError, match="path identities conflict"):
        rehearsal_module._unique_payloads((publication, changed))


def test_destination_recovery_constructor_rejects_type_and_duplicate_symbol(
    tmp_path: Path,
) -> None:
    root = _governed_root(tmp_path)
    with pytest.raises(ImmutableWriteError, match="publications are invalid"):
        _bare_destination(
            root,
            recovered_publications=cast(tuple[InstrumentPublication, ...], (object(),)),
        )

    publication = InstrumentPublication(
        symbol="XLK",
        requested_at=datetime(2026, 9, 7, 12, 0, tzinfo=UTC),
        request_manifest=cast(Any, object()),
        source_manifest=cast(Any, object()),
        source_model=cast(Any, object()),
        stored_raw=cast(Any, object()),
        partition=cast(Any, object()),
        record_count=1,
    )
    with pytest.raises(ImmutableWriteError, match="identities are duplicated"):
        _bare_destination(root, recovered_publications=(publication, publication))


def test_synthetic_client_and_destination_refuse_foreign_reservations(tmp_path: Path) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    reservation = AdapterAttemptReservation(
        reservation_id="adapter-attempt-000001",
        run_id="foreign-run",
        plan_sha256="A" * 64,
        symbol="XLF",
        logical_request_ordinal=1,
        symbol_attempt_ordinal=1,
        adapter_attempt_ordinal=1,
        endpoint_identity="https://query2.finance.yahoo.com/v8/finance/chart/XLF",
        reserved_at=datetime(2026, 9, 7, 12, 0, tzinfo=UTC),
    )
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/synthetic/foreign-ledger",
        run_id="foreign-run",
        plan_sha256="A" * 64,
    )
    client = SyntheticNoContactClient(
        ledger,
        xnys_sessions(CUTOFF, CUTOFF),
        rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC)),
    )

    with pytest.raises(SourceResponseError, match="does not bind"):
        client.fetch_governed(request, reservation)
    with pytest.raises(SourceResponseError, match="reservation is foreign"):
        destination.prepare_attempt(request, adapter_reservation=reservation)
    with pytest.raises(SourceResponseError, match="reservation is foreign"):
        destination.publish_instrument(
            request,
            cast(SyntheticPendingHistory, object()),
            adapter_reservation=reservation,
        )


def test_destination_request_and_response_shape_guards(tmp_path: Path) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    first = destination._publish_request(request, requested_at=clock())
    second = destination._publish_request(request, requested_at=clock())
    assert first == second

    with pytest.raises(SourceResponseError, match="receipt is invalid"):
        destination._receipt_before_alignment(request, cast(Any, object()))
    pending = rehearsal_module._synthetic_pending(
        request,
        xnys_sessions(CUTOFF, CUTOFF),
        clock,
    )
    mismatched = replace(
        pending,
        request=HistoryRequest(
            symbol="XLF",
            start=CUTOFF,
            end=CUTOFF + timedelta(days=1),
        ),
    )
    with pytest.raises(SourceResponseError, match="does not bind its request"):
        destination._receipt_before_alignment(request, mismatched)

    with pytest.raises(SourceResponseError, match="metadata is incomplete"):
        destination._validate_receipt_metadata(cast(Any, object()))
    with pytest.raises(SourceResponseError, match="metadata is invalid"):
        destination._validate_receipt_metadata(
            SimpleNamespace(
                content_type="text/plain",
                status_code=200,
                retry_after_seconds=None,
                body_truncated=False,
            )
        )
    with pytest.raises(SourceResponseError, match="pending history is invalid"):
        destination._validate_alignment(
            request,
            cast(
                Any, SimpleNamespace(to_provider_page=lambda: (_ for _ in ()).throw(ValueError()))
            ),
            pending.receipt,
        )
    with pytest.raises(SourceResponseError, match="aligned provider page is invalid"):
        destination._validate_alignment(
            request,
            cast(Any, SimpleNamespace(to_provider_page=lambda: object())),
            pending.receipt,
        )
    incomplete = replace(pending, page=pending.page.model_copy(update={"cursor": "next"}))
    with pytest.raises(SourceResponseError, match="provider page is incomplete"):
        destination._validate_alignment(request, incomplete, pending.receipt)


def test_destination_rejects_untracked_symbol_and_missing_request(tmp_path: Path) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    unknown = HistoryRequest(
        symbol="XLK",
        start=CUTOFF,
        end=CUTOFF + timedelta(days=1),
    ).model_copy(update={"symbol": "AAPL"})
    with pytest.raises(SourceResponseError, match="outside core19"):
        destination.materialize(
            unknown,
            cast(SyntheticPendingHistory, object()),
            requested_at=clock(),
            attempt_number=1,
        )
    known = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    with pytest.raises(ImmutableWriteError, match="no pre-client request manifest"):
        destination.materialize(
            known,
            cast(SyntheticPendingHistory, object()),
            requested_at=clock(),
            attempt_number=1,
        )


@pytest.mark.parametrize("destination", [".", "..", "bad/path", " bad"])
def test_rehearsal_destination_rejects_unsafe_leaf(tmp_path: Path, destination: str) -> None:
    root = _governed_root(tmp_path)
    with pytest.raises(SourceConfigurationError, match="safe leaf"):
        rehearsal_module._destination_path(root, destination)


def test_rehearsal_destination_reports_absent_and_existing_paths(tmp_path: Path) -> None:
    root = _governed_root(tmp_path)
    target, exists = rehearsal_module._destination_path(root, "boundary-proof")
    assert exists is False
    target.mkdir(parents=True)
    observed, exists = rehearsal_module._destination_path(root, "boundary-proof")
    assert observed == target
    assert exists is True
    with pytest.raises(ImmutableWriteError, match="collided"):
        rehearsal_module._create_disposable_root(root, target)


def test_existing_disposable_root_rejects_changed_marker(tmp_path: Path) -> None:
    root = _governed_root(tmp_path)
    target, exists = rehearsal_module._destination_path(root, "changed-marker")
    assert exists is False
    rehearsal_root = rehearsal_module._create_disposable_root(root, target)
    (rehearsal_root / "AGENTS.md").write_bytes(b"changed\n")
    with pytest.raises(ImmutableWriteError, match="markers changed"):
        rehearsal_module._validate_existing_disposable_root(root, target)


def test_rehearsal_session_validation_rejects_old_weekend_and_calendar_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(SourceConfigurationError, match="newer than"):
        rehearsal_module._validated_sessions(FROZEN_PARENT_CUTOFF)
    with pytest.raises(SourceConfigurationError, match="not an XNYS session"):
        rehearsal_module._validated_sessions(date(2026, 9, 5))

    def fail_calendar(_start: date, _end: date) -> Never:
        raise TradingCalendarError("synthetic calendar failure")

    monkeypatch.setattr(rehearsal_module, "xnys_sessions", fail_calendar)
    with pytest.raises(SourceConfigurationError, match="window is invalid"):
        rehearsal_module._validated_sessions(CUTOFF)


def _boundary_request_model() -> tuple[HistoryRequest, YFinanceRequestManifest, bytes]:
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    model = rehearsal_module._request_manifest(
        request,
        run_id="ir-i1-manifest-boundary",
        requested_at=datetime(2026, 9, 7, 12, 0, tzinfo=UTC),
        policy=IncrementalRehearsalPolicy(),
    )
    return request, model, canonical_manifest_bytes(model)


def test_recovery_manifest_loader_normalizes_unreadable_or_invalid_payload(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    _request, model, _payload = _boundary_request_model()
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args, **_kwargs: b"{")

    with pytest.raises(ImmutableWriteError, match="unavailable or invalid"):
        rehearsal_module._load_published_manifest(
            root,
            root / "data/raw/yahoo",
            cast(ImmutableManifestStore, object()),
            kind="requests",
            identity=cast(Any, model).request_manifest_id,
            model_class=type(model),
            identity_of=lambda loaded: loaded.request_manifest_id,
        )


def test_recovery_manifest_loader_preserves_canonicalization_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    _request, model, payload = _boundary_request_model()
    canonical_failure = ImmutableWriteError("synthetic canonicalization refusal")
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args, **_kwargs: payload)

    def fail_canonical(_model: object) -> bytes:
        raise canonical_failure

    monkeypatch.setattr(rehearsal_module, "canonical_manifest_bytes", fail_canonical)
    with pytest.raises(ImmutableWriteError) as exc_info:
        rehearsal_module._load_published_manifest(
            root,
            root / "data/raw/yahoo",
            cast(ImmutableManifestStore, object()),
            kind="requests",
            identity=cast(Any, model).request_manifest_id,
            model_class=type(model),
            identity_of=lambda loaded: loaded.request_manifest_id,
        )
    assert exc_info.value is canonical_failure


@pytest.mark.parametrize("mismatch", ["identity", "noncanonical_bytes"])
def test_recovery_manifest_loader_rejects_identity_or_byte_noncanonicality(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mismatch: str,
) -> None:
    root = tmp_path / mismatch
    _request, model, canonical = _boundary_request_model()
    payload = canonical if mismatch == "identity" else b"\n" + canonical
    identity = (
        "request-ir-i1-manifest-boundary-xlf"
        if mismatch == "identity"
        else cast(Any, model).request_manifest_id
    )
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args, **_kwargs: payload)

    with pytest.raises(ImmutableWriteError, match="is not canonical"):
        rehearsal_module._load_published_manifest(
            root,
            root / "data/raw/yahoo",
            cast(ImmutableManifestStore, object()),
            kind="requests",
            identity=identity,
            model_class=type(model),
            identity_of=lambda loaded: loaded.request_manifest_id,
        )


class _SyntheticLedgerForInventory:
    def verify_summary(self, *_args: object, **_kwargs: object) -> None:
        return None

    def verified_adapter_attempts(self, **_kwargs: object) -> tuple[object, ...]:
        return ()


def _inventory_summary(raw_path: Path) -> object:
    return SimpleNamespace(
        path=raw_path / "attempt-ledgers/ir-i1-boundary/summary.json",
        summary=SimpleNamespace(run_id="ir-i1-boundary", plan_sha256="A" * 64),
    )


def _empty_inventory() -> object:
    return SimpleNamespace(entries=())


def test_child_inventory_rejects_artifact_outside_exact_raw_root(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    raw_path = root / "data/raw/yahoo"
    artifact = StoredPayload(root / "elsewhere/payload.json", "A" * 64, 1, created=False)
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableAttemptLedger",
        lambda *_args, **_kwargs: _SyntheticLedgerForInventory(),
    )

    with pytest.raises(ImmutableWriteError, match="escaped its exact raw root"):
        rehearsal_module._build_exact_child_inventory_entries(
            root,
            raw_path,
            baseline_inventory=cast(Any, _empty_inventory()),
            attempt_summary=cast(Any, _inventory_summary(raw_path)),
            child_artifacts=(artifact,),
        )


def test_child_inventory_rejects_conflicting_duplicate_artifact_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    raw_path = root / "data/raw/yahoo"
    artifact_path = raw_path / "responses/duplicate.json"
    first = StoredPayload(artifact_path, "A" * 64, 1, created=False)
    changed = StoredPayload(artifact_path, "B" * 64, 1, created=False)
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableAttemptLedger",
        lambda *_args, **_kwargs: _SyntheticLedgerForInventory(),
    )

    with pytest.raises(ImmutableWriteError, match="artifact path identities conflict"):
        rehearsal_module._build_exact_child_inventory_entries(
            root,
            raw_path,
            baseline_inventory=cast(Any, _empty_inventory()),
            attempt_summary=cast(Any, _inventory_summary(raw_path)),
            child_artifacts=(first, changed),
        )


def test_child_inventory_rejects_conflict_with_baseline_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    raw_path = root / "data/raw/yahoo"
    artifact_path = raw_path / "responses/child.json"
    artifact = StoredPayload(artifact_path, "A" * 64, 1, created=False)
    baseline_entry = RawInventoryFileIdentity(
        artifact_path.relative_to(root).as_posix(),
        1,
        "B" * 64,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableAttemptLedger",
        lambda *_args, **_kwargs: _SyntheticLedgerForInventory(),
    )
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args, **_kwargs: b"summary")

    with pytest.raises(ImmutableWriteError, match="baseline identity"):
        rehearsal_module._build_exact_child_inventory_entries(
            root,
            raw_path,
            baseline_inventory=cast(Any, SimpleNamespace(entries=(baseline_entry,))),
            attempt_summary=cast(Any, _inventory_summary(raw_path)),
            child_artifacts=(artifact,),
        )


def test_child_inventory_rejects_raw_tree_finding_before_comparison(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    raw_path = root / "data/raw/yahoo"
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableAttemptLedger",
        lambda *_args, **_kwargs: _SyntheticLedgerForInventory(),
    )
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args, **_kwargs: b"summary")
    monkeypatch.setattr(
        rehearsal_module,
        "inventory_raw_tree",
        lambda *_args: ((), (cast(Any, object()),)),
    )

    with pytest.raises(ImmutableWriteError, match="cannot be inventoried safely"):
        rehearsal_module._build_exact_child_inventory_entries(
            root,
            raw_path,
            baseline_inventory=cast(Any, _empty_inventory()),
            attempt_summary=cast(Any, _inventory_summary(raw_path)),
            child_artifacts=(),
        )


@pytest.mark.parametrize("invalid_receipt", ["url", "byte_count", "chronology"])
def test_destination_rejects_invalid_chart_receipt_before_raw_publication(
    tmp_path: Path,
    invalid_receipt: str,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    pending = rehearsal_module._synthetic_pending(request, xnys_sessions(CUTOFF, CUTOFF), clock)
    if invalid_receipt == "url":
        receipt = replace(pending.receipt, safe_url="https://example.invalid/chart/XLK")
    elif invalid_receipt == "byte_count":
        receipt = replace(pending.receipt, byte_count=pending.receipt.byte_count + 1)
    else:
        receipt = replace(
            pending.receipt,
            retrieval_time=pending.receipt.retrieval_started_at - timedelta(microseconds=1),
        )

    with pytest.raises(SourceResponseError, match="chart receipt is invalid"):
        destination._receipt_before_alignment(request, replace(pending, receipt=receipt))


def test_alignment_defense_rejects_disagreement_between_raw_and_provider_parsers(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    pending = rehearsal_module._synthetic_pending(request, xnys_sessions(CUTOFF, CUTOFF), clock)
    monkeypatch.setattr(rehearsal_module, "parse_yfinance_payload", lambda _payload: object())
    monkeypatch.setattr(rehearsal_module, "parse_yahoo_chart_v8", lambda *_args: object())
    monkeypatch.setattr(rehearsal_module, "validate_yahoo_chart_v8", lambda *_args: None)

    with pytest.raises(SourceResponseError, match="Raw chart and aligned provider page disagree"):
        destination._validate_alignment(request, pending, pending.receipt)


def test_alignment_rejects_session_sequence_outside_exact_rehearsal_window(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    pending = rehearsal_module._synthetic_pending(request, xnys_sessions(CUTOFF, CUTOFF), clock)
    parsed = SimpleNamespace(records=(SimpleNamespace(session_date=CUTOFF - timedelta(days=1)),))
    monkeypatch.setattr(rehearsal_module, "parse_yfinance_payload", lambda _payload: parsed)
    monkeypatch.setattr(rehearsal_module, "parse_yahoo_chart_v8", lambda *_args: parsed)
    monkeypatch.setattr(rehearsal_module, "validate_yahoo_chart_v8", lambda *_args: None)

    with pytest.raises(SourceResponseError, match="exact XNYS rehearsal window"):
        destination._validate_alignment(request, pending, pending.receipt)


def test_materialization_rejects_response_that_predates_request_reservation(
    tmp_path: Path,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    pending = rehearsal_module._synthetic_pending(request, xnys_sessions(CUTOFF, CUTOFF), clock)
    requested_at = pending.receipt.retrieval_started_at + timedelta(seconds=1)
    destination._publish_request(request, requested_at=requested_at)

    with pytest.raises(SourceResponseError, match="predates its request reservation"):
        destination.materialize(
            request,
            pending,
            requested_at=requested_at,
            attempt_number=1,
        )


def test_materialization_rejects_changed_request_publication_identity(
    tmp_path: Path,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    clock = rehearsal_module._DeterministicClock(datetime(2026, 9, 7, 12, 0, tzinfo=UTC))
    requested_at = clock()
    publication = destination._publish_request(request, requested_at=requested_at)
    destination._requests[request.symbol] = replace(
        publication,
        manifest_id="request-ir-i1-boundary-proof-xlk-changed",
    )
    pending = rehearsal_module._synthetic_pending(
        request,
        xnys_sessions(CUTOFF, CUTOFF),
        clock,
    )

    with pytest.raises(ImmutableWriteError, match="publication identity changed"):
        destination.materialize(
            request,
            pending,
            requested_at=requested_at,
            attempt_number=1,
        )


def test_snapshot_publication_guards_reject_wrong_parent_order_and_child_prerequisites(
    tmp_path: Path,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    with pytest.raises(ImmutableWriteError, match="not ordered core19"):
        destination.publish_initial_snapshot((), snapshot_id="snapshot-invalid")
    with pytest.raises(ImmutableWriteError, match="completion prerequisites disagree"):
        destination.publish_complete(
            cast(Any, object()),
            (),
            cast(Any, object()),
        )


def test_destination_path_rejects_post_resolution_escape_and_inspection_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    real_governed_path = governed_lexical_path
    calls = 0

    def escape_second_path(path: str | Path, observed_root: Path) -> Path:
        nonlocal calls
        calls += 1
        if calls == 2:
            return root / "not-the-synthetic-base" / "boundary"
        return real_governed_path(path, observed_root)

    monkeypatch.setattr(rehearsal_module, "governed_lexical_path", escape_second_path)
    with pytest.raises(SourceConfigurationError, match="escaped its synthetic base"):
        rehearsal_module._destination_path(root, "boundary")

    monkeypatch.setattr(rehearsal_module, "governed_lexical_path", real_governed_path)

    def fail_inspection(*_args: object) -> Never:
        raise PathContainmentError("synthetic namespace shift")

    monkeypatch.setattr(rehearsal_module, "inspect_existing_components", fail_inspection)
    with pytest.raises(ImmutableWriteError, match="cannot be inspected safely") as exc_info:
        rehearsal_module._destination_path(root, "boundary")
    assert isinstance(exc_info.value.__cause__, PathContainmentError)


def test_disposable_root_creation_and_recovery_normalize_namespace_failures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    target = root / "data/synthetic/incremental-rehearsal/boundary"
    creation_failure = GovernedFileError("synthetic creation containment failure")

    def fail_creation(*_args: object, **_kwargs: object) -> Never:
        raise creation_failure

    monkeypatch.setattr(rehearsal_module, "ensure_governed_directory", fail_creation)
    with pytest.raises(ImmutableWriteError, match="could not be created safely") as exc_info:
        rehearsal_module._create_disposable_root(root, target)
    assert exc_info.value.__cause__ is creation_failure

    recovery_failure = GovernedFileError("synthetic recovery containment failure")

    def fail_recovery(*_args: object, **_kwargs: object) -> Never:
        raise recovery_failure

    monkeypatch.setattr(rehearsal_module, "validate_project_root", fail_recovery)
    with pytest.raises(ImmutableWriteError, match="not an exact recoverable") as exc_info:
        rehearsal_module._validate_existing_disposable_root(root, target)
    assert exc_info.value.__cause__ is recovery_failure


@pytest.mark.parametrize(
    ("stage", "message"),
    [
        ("request_changed", "request manifest changed"),
        ("request_predates", "response predates its request"),
        ("fixture_sessions", "fixture sessions changed"),
        ("source_changed", "source manifest changed"),
        ("raw_changed", "raw fixture bytes changed"),
    ],
)
def test_instrument_recovery_rejects_changed_publication_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stage: str,
    message: str,
) -> None:
    root = tmp_path / "project"
    raw_path = root / "data/raw/yahoo"
    request = HistoryRequest(symbol="XLK", start=CUTOFF, end=CUTOFF + timedelta(days=1))
    requested_at = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)
    retrieval_started_at = requested_at + timedelta(microseconds=1)
    retrieval_time = requested_at + timedelta(microseconds=2)
    session = SimpleNamespace(session_date=CUTOFF, close_time=retrieval_time)
    expected_request = SimpleNamespace(
        request_manifest_id="request-ir-i1-recovery-xlk",
        requested_at=(
            retrieval_started_at + timedelta(seconds=1)
            if stage == "request_predates"
            else requested_at
        ),
    )
    request_model = (
        SimpleNamespace(
            request_manifest_id=expected_request.request_manifest_id,
            requested_at=requested_at,
            changed=True,
        )
        if stage == "request_changed"
        else expected_request
    )
    expected_source = SimpleNamespace(
        source_manifest_id="source-ir-i1-recovery-xlk-attempt-1-complete"
    )
    source_model = (
        SimpleNamespace(source_manifest_id=expected_source.source_manifest_id, changed=True)
        if stage == "source_changed"
        else expected_source
    )
    publication = SimpleNamespace(manifest_id="synthetic-publication")
    load_results = iter(
        (
            (publication, request_model),
            (publication, source_model),
        )
    )
    raw_payload = b'{"chart":{"result":[]}}'
    parsed_session = CUTOFF - timedelta(days=1) if stage == "fixture_sessions" else CUTOFF
    stored = StoredPayload(
        raw_path / "responses/sha256/AA/payload.json",
        "A" * 64,
        len(raw_payload),
        created=False,
    )
    raw_store = SimpleNamespace(
        base_path=raw_path / "responses",
        verify=lambda _stored: stored,
        project_relative_path=lambda _stored: "data/raw/yahoo/responses/payload.json",
    )

    monkeypatch.setattr(
        rehearsal_module, "_request_manifest", lambda *_args, **_kwargs: expected_request
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: next(load_results),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_fixture_documents",
        lambda *_args: (raw_payload, b"aligned"),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "parse_yahoo_chart_v8",
        lambda *_args: SimpleNamespace(records=(SimpleNamespace(session_date=parsed_session),)),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_expected_source_manifest",
        lambda **_kwargs: expected_source,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "safe_read_bytes",
        lambda *_args, **_kwargs: b"changed" if stage == "raw_changed" else raw_payload,
    )

    with pytest.raises(ImmutableWriteError, match=message):
        rehearsal_module._recover_instrument_publication(
            root,
            raw_path,
            cast(Any, raw_store),
            cast(Any, object()),
            run_id="ir-i1-recovery",
            request=request,
            sessions=cast(Any, (session,)),
            policy=IncrementalRehearsalPolicy(),
            attempt_number=1,
            requested_at=requested_at,
            retrieval_started_at=retrieval_started_at,
            retrieval_time=retrieval_time,
        )


def test_raw_file_identity_recovery_rejects_changed_root_or_escaped_member(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    exact_raw_path = root / rehearsal_module.REHEARSAL_RAW_PATH
    with pytest.raises(ImmutableWriteError, match="raw root identity changed"):
        rehearsal_module._raw_file_identities(
            root,
            root / "different/raw",
            manifests=(),
            payloads=(),
        )

    escaped = SimpleNamespace(
        path=tmp_path / "outside.json",
        byte_count=1,
        content_sha256="A" * 64,
    )
    with pytest.raises(ImmutableWriteError, match="member escaped"):
        rehearsal_module._raw_file_identities(
            root,
            exact_raw_path,
            manifests=cast(Any, (escaped,)),
            payloads=(),
        )


def test_raw_file_identity_recovery_rejects_conflicting_duplicate(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    raw_path = root / rehearsal_module.REHEARSAL_RAW_PATH
    member_path = raw_path / "responses/duplicate.json"
    manifest = SimpleNamespace(
        path=member_path,
        byte_count=1,
        content_sha256="A" * 64,
    )
    payload = StoredPayload(member_path, "B" * 64, 1, created=False)

    with pytest.raises(ImmutableWriteError, match="raw identities conflict"):
        rehearsal_module._raw_file_identities(
            root,
            raw_path,
            manifests=cast(Any, (manifest,)),
            payloads=(payload,),
        )


@pytest.mark.parametrize(
    ("stage", "message"),
    [
        ("quality", "parent quality manifest changed"),
        ("run", "parent run manifest changed"),
        ("snapshot", "parent snapshot changed"),
    ],
)
def test_parent_graph_recovery_rejects_changed_manifest_models(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stage: str,
    message: str,
) -> None:
    root = tmp_path / "project"
    run_id = "ir-i1-parent-recovery"
    session = SimpleNamespace(session_date=CUTOFF, close_time=datetime(2026, 9, 4, tzinfo=UTC))
    requests = tuple(
        HistoryRequest(
            symbol=symbol,
            start=FROZEN_HISTORY_START,
            end=FROZEN_PARENT_CUTOFF + timedelta(days=1),
        )
        for symbol in CORE_UNIVERSE_SYMBOLS
    )
    plan = SimpleNamespace(requests=requests)
    quality_expected = SimpleNamespace(quality_manifest_id="quality-parent")
    run_expected = SimpleNamespace(run_id=f"parent-{run_id}")
    snapshot_expected = SimpleNamespace(snapshot_id=f"snapshot-parent-{run_id}")

    def publication_for(request: HistoryRequest) -> object:
        return SimpleNamespace(
            source_manifest=SimpleNamespace(manifest_id=f"source-{request.symbol}"),
            partition=SimpleNamespace(symbol=request.symbol),
        )

    quality_model = object() if stage == "quality" else quality_expected
    run_model = object() if stage == "run" else run_expected
    snapshot_model = object() if stage == "snapshot" else snapshot_expected
    loaded = iter(
        (
            (SimpleNamespace(manifest_id="quality-parent"), quality_model),
            (SimpleNamespace(manifest_id="run-parent"), run_model),
            (SimpleNamespace(manifest_id="snapshot-parent"), snapshot_model),
        )
    )

    monkeypatch.setattr(rehearsal_module, "ImmutablePayloadStore", lambda *_args: object())
    monkeypatch.setattr(rehearsal_module, "ImmutableManifestStore", lambda *_args: object())
    monkeypatch.setattr(rehearsal_module, "xnys_sessions", lambda *_args: (session,))
    monkeypatch.setattr(rehearsal_module, "build_incremental_plan", lambda **_kwargs: plan)
    monkeypatch.setattr(
        rehearsal_module,
        "_recover_instrument_publication",
        lambda *_args, request, **_kwargs: publication_for(request),
    )
    monkeypatch.setattr(rehearsal_module, "_quality_manifest", lambda **_kwargs: quality_expected)
    monkeypatch.setattr(
        rehearsal_module,
        "_expected_run_manifest",
        lambda **_kwargs: run_expected,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "SnapshotManifest",
        lambda **_kwargs: snapshot_expected,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: next(loaded),
    )

    with pytest.raises(ImmutableWriteError, match=message):
        rehearsal_module._recover_parent_graph(
            root,
            cutoff=CUTOFF,
            policy=IncrementalRehearsalPolicy(),
            run_id=run_id,
            dependency_lock_sha256="A" * 64,
            configuration_fingerprint="B" * 64,
            command_identity="synthetic recovery boundary",
        )


class _SealedLedgerBoundary:
    def __init__(self, summary: object, attempts: tuple[object, ...]) -> None:
        self._summary = summary
        self._attempts = attempts

    def summarize(self, **_kwargs: object) -> object:
        return self._summary

    def verify_summary(self, *_args: object, **_kwargs: object) -> None:
        return None

    def verified_adapter_attempts(self, **_kwargs: object) -> tuple[object, ...]:
        return self._attempts


def _sealed_recovery_evidence(
    plan: IncrementalAcquisitionPlan,
) -> tuple[object, tuple[object, ...]]:
    origin = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)
    attempts: list[object] = []
    for ordinal, request in enumerate(plan.requests, start=1):
        reserved_at = origin + timedelta(microseconds=ordinal * 10)
        reservation = SimpleNamespace(
            run_id=plan.run_id,
            plan_sha256=plan.content_sha256,
            symbol=request.symbol,
            logical_request_ordinal=ordinal,
            symbol_attempt_ordinal=1,
            adapter_attempt_ordinal=ordinal,
            endpoint_identity=endpoint_identity_for(request.symbol),
            reserved_at=reserved_at,
        )
        attempts.append(
            SimpleNamespace(
                reservation=reservation,
                outcome=SimpleNamespace(
                    outcome=AdapterOutcome.SUCCEEDED,
                    detail_code="MATERIALIZED_AND_PUBLISHED",
                    recorded_at=reserved_at + timedelta(microseconds=5),
                ),
                egress_disposition=SimpleNamespace(
                    disposition=EgressDisposition.NO_CONTACT,
                    recorded_at=reserved_at + timedelta(microseconds=2),
                ),
            )
        )
    terminal = SimpleNamespace(
        run_id=plan.run_id,
        plan_sha256=plan.content_sha256,
        adapter_reservation_count=len(CORE_UNIVERSE_SYMBOLS),
        adapter_outcome_count=len(CORE_UNIVERSE_SYMBOLS),
        egress_reservation_count=len(CORE_UNIVERSE_SYMBOLS),
        egress_disposition_count=len(CORE_UNIVERSE_SYMBOLS),
        logical_request_count=len(CORE_UNIVERSE_SYMBOLS),
        no_contact_count=len(CORE_UNIVERSE_SYMBOLS),
        contacted_count=0,
        contact_possible_count=0,
        authority_consumed=False,
        complete=True,
        per_symbol_adapter_counts=tuple(
            SimpleNamespace(symbol=symbol, adapter_attempt_count=1)
            for symbol in CORE_UNIVERSE_SYMBOLS
        ),
        recorded_at=cast(Any, attempts[-1]).outcome.recorded_at + timedelta(microseconds=1),
    )
    return SimpleNamespace(summary=terminal), tuple(attempts)


@pytest.mark.parametrize(
    ("stage", "message"),
    [
        ("plan", "plan does not match"),
        ("missing_summary", "no sealed finalization"),
        ("terminal", "summary is not exact core19"),
        ("attempt_count", "attempts are not exact core19"),
        ("attempt_evidence", "attempt evidence changed"),
        ("summary_time", "summary timestamp changed"),
    ],
)
def test_sealed_recovery_rejects_changed_or_incomplete_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stage: str,
    message: str,
) -> None:
    root = tmp_path / "project"
    plan = build_incremental_plan(
        run_id="ir-i1-sealed-boundary",
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=CUTOFF + timedelta(days=1),
    )
    close_time = datetime(2026, 9, 4, 20, 0, tzinfo=UTC)
    sessions = cast(Any, (SimpleNamespace(session_date=CUTOFF, close_time=close_time),))
    summary, attempts = _sealed_recovery_evidence(plan)
    terminal = cast(Any, summary).summary
    if stage == "terminal":
        terminal.contacted_count = 1
    elif stage == "attempt_count":
        attempts = attempts[:-1]
    elif stage == "attempt_evidence":
        cast(Any, attempts[0]).outcome.detail_code = "CHANGED"
    elif stage == "summary_time":
        terminal.recorded_at += timedelta(seconds=1)

    publication = SimpleNamespace(
        content_sha256=plan.content_sha256,
        byte_count=len(plan.canonical_bytes()),
    )
    persisted_plan: object = object() if stage == "plan" else plan
    ledger = _SealedLedgerBoundary(summary, attempts)
    monkeypatch.setattr(rehearsal_module, "ImmutablePayloadStore", lambda *_args: object())
    monkeypatch.setattr(rehearsal_module, "ImmutableManifestStore", lambda *_args: object())
    monkeypatch.setattr(
        rehearsal_module,
        "_load_published_manifest",
        lambda *_args, **_kwargs: (publication, persisted_plan),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "safe_read_bytes",
        lambda *_args, **_kwargs: None if stage == "missing_summary" else b"summary",
    )
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableAttemptLedger",
        lambda *_args, **_kwargs: ledger,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_recover_instrument_publication",
        lambda *_args, request, **_kwargs: SimpleNamespace(symbol=request.symbol),
    )

    with pytest.raises(ImmutableWriteError, match=message):
        rehearsal_module._recover_sealed_finalization(
            root,
            plan=plan,
            sessions=sessions,
            policy=IncrementalRehearsalPolicy(),
            dependency_lock_sha256="A" * 64,
            configuration_fingerprint="B" * 64,
            command_identity="synthetic sealed recovery boundary",
        )


def test_rehearsal_result_rejects_inconsistent_authority_evidence(tmp_path: Path) -> None:
    with pytest.raises(ImmutableWriteError, match="authority evidence is inconsistent"):
        rehearsal_module._rehearsal_result(
            validated_root=tmp_path,
            rehearsal_root=tmp_path / "destination",
            run_id="ir-i1-result-boundary",
            cutoff=CUTOFF,
            plan=cast(Any, object()),
            sessions=cast(Any, (SimpleNamespace(session_date=CUTOFF),)),
            parent=cast(Any, object()),
            publications=(),
            attempt_summary=cast(Any, SimpleNamespace(summary=SimpleNamespace())),
            completion=cast(Any, object()),
        )


def test_child_publication_rejects_nonpassing_final_inventory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = _governed_root(tmp_path)
    destination = _bare_destination(root)
    plan = build_incremental_plan(
        run_id="ir-i1-boundary-proof",
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=CUTOFF + timedelta(days=1),
    )
    requested_at = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)
    publications = tuple(
        SimpleNamespace(
            symbol=symbol,
            requested_at=requested_at,
            request_manifest=SimpleNamespace(manifest_id=f"request-{symbol}"),
            source_manifest=SimpleNamespace(manifest_id=f"source-{symbol}"),
            stored_raw=SimpleNamespace(path=root / f"responses/{symbol}.json"),
            partition=SimpleNamespace(symbol=symbol),
        )
        for symbol in CORE_UNIVERSE_SYMBOLS
    )
    destination._publications = list(cast(Any, publications))
    destination._parent = cast(
        Any,
        SimpleNamespace(
            snapshot_model=SimpleNamespace(snapshot_id="snapshot-parent"),
            snapshot_manifest=SimpleNamespace(content_sha256="A" * 64),
            ancestor_manifests=(),
            payloads=(),
        ),
    )
    destination._baseline_inventory = cast(Any, SimpleNamespace(entries=()))
    destination._attempt_plan_manifest = cast(Any, SimpleNamespace(manifest_id="plan"))
    published = SimpleNamespace(content_sha256="B" * 64)
    destination._manifest_store = cast(
        Any,
        SimpleNamespace(
            publish=lambda _model: published,
            publish_child_snapshot_last=lambda *_args, **_kwargs: published,
        ),
    )
    summary = SimpleNamespace(
        plan_sha256=plan.content_sha256,
        summary_id="attempt-summary-boundary",
    )
    attempt_summary = SimpleNamespace(
        summary=summary,
        content_sha256="C" * 64,
        byte_count=1,
    )
    child_inventory = SimpleNamespace(entries=())
    monkeypatch.setattr(
        rehearsal_module,
        "_quality_manifest",
        lambda **_kwargs: SimpleNamespace(quality_manifest_id="quality-boundary"),
    )
    monkeypatch.setattr(
        IncrementalRawDestination,
        "_complete_run_manifest",
        lambda *_args, **_kwargs: object(),
    )
    monkeypatch.setattr(rehearsal_module, "ChildSnapshotManifest", lambda **_kwargs: object())
    monkeypatch.setattr(rehearsal_module, "_unique_payloads", lambda _items: ())
    monkeypatch.setattr(
        rehearsal_module,
        "_build_exact_child_inventory_entries",
        lambda *_args, **_kwargs: (),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "build_raw_vintage_inventory",
        lambda **_kwargs: child_inventory,
    )
    monkeypatch.setattr(
        rehearsal_module,
        "build_raw_union_inventory",
        lambda **_kwargs: object(),
    )
    monkeypatch.setattr(
        rehearsal_module, "publish_versioned_raw_inventory", lambda *_args, **_kwargs: None
    )
    monkeypatch.setattr(
        rehearsal_module,
        "verify_versioned_raw_inventory",
        lambda *_args, **_kwargs: SimpleNamespace(status="FAIL"),
    )

    with pytest.raises(ImmutableWriteError, match="inventory did not pass"):
        destination.publish_complete(
            plan,
            cast(Any, publications),
            cast(Any, attempt_summary),
        )


def test_entrypoint_normalizes_invalid_plan_construction(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    monkeypatch.setattr(rehearsal_module, "validate_project_root", lambda _root: root)
    monkeypatch.setattr(
        rehearsal_module,
        "_destination_path",
        lambda *_args: (root / "destination", False),
    )
    monkeypatch.setattr(
        rehearsal_module,
        "_validated_sessions",
        lambda _cutoff: (SimpleNamespace(session_date=CUTOFF),),
    )

    def fail_plan(**_kwargs: object) -> Never:
        raise ValueError("synthetic invalid plan")

    monkeypatch.setattr(rehearsal_module, "build_incremental_plan", fail_plan)
    with pytest.raises(SourceConfigurationError, match="plan is invalid"):
        run_incremental_vintage(
            mode="REHEARSE",
            root=root,
            cutoff=CUTOFF,
            run_id="ir-i1-invalid-plan",
            destination="destination",
        )


def test_entrypoint_rejects_invalid_policy_before_root_inspection(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    inspected = False

    def inspect_root(_root: Path) -> Path:
        nonlocal inspected
        inspected = True
        return _root

    monkeypatch.setattr(rehearsal_module, "validate_project_root", inspect_root)
    with pytest.raises(SourceConfigurationError, match="policy is invalid"):
        run_incremental_vintage(
            mode="REHEARSE",
            root=tmp_path,
            cutoff=CUTOFF,
            run_id="ir-i1-invalid-policy",
            destination="destination",
            policy=cast(Any, object()),
        )
    assert inspected is False


def test_entrypoint_rejects_unretained_recovered_finalization(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    target = root / "destination"
    plan = build_incremental_plan(
        run_id="ir-i1-recovered-boundary",
        mode=IncrementalAcquisitionMode.REHEARSE,
        start=FROZEN_HISTORY_START,
        end=CUTOFF + timedelta(days=1),
    )
    recorded_at = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)
    recovered = SimpleNamespace(
        attempt_summary=SimpleNamespace(summary=SimpleNamespace(recorded_at=recorded_at)),
        plan_publication=object(),
        parent=object(),
        baseline_inventory=object(),
        publications=(),
    )
    child = SimpleNamespace(
        completion=SimpleNamespace(snapshot_model=SimpleNamespace(snapshot_id="expected")),
        publish_complete=lambda *_args: "changed",
    )
    monkeypatch.setattr(rehearsal_module, "validate_project_root", lambda _root: root)
    monkeypatch.setattr(rehearsal_module, "_destination_path", lambda *_args: (target, True))
    monkeypatch.setattr(
        rehearsal_module, "_validated_sessions", lambda _cutoff: (SimpleNamespace(),)
    )
    monkeypatch.setattr(rehearsal_module, "build_incremental_plan", lambda **_kwargs: plan)
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args: b"lock")
    monkeypatch.setattr(rehearsal_module, "_configuration_fingerprint", lambda *_args: "B" * 64)
    monkeypatch.setattr(
        rehearsal_module, "_validate_existing_disposable_root", lambda *_args: target
    )
    monkeypatch.setattr(
        rehearsal_module, "_recover_sealed_finalization", lambda *_args, **_kwargs: recovered
    )
    monkeypatch.setattr(
        rehearsal_module, "IncrementalRawDestination", lambda *_args, **_kwargs: child
    )

    with pytest.raises(ImmutableWriteError, match="finalization was not retained"):
        run_incremental_vintage(
            mode="REHEARSE",
            root=root,
            cutoff=CUTOFF,
            run_id=plan.run_id,
            destination="destination",
        )


class _EntrypointDestinationBoundary:
    def __init__(self, root: Path, *, child: bool) -> None:
        self.raw_path = root / rehearsal_module.REHEARSAL_RAW_PATH
        self._publications: list[object] = []
        self.completion = (
            SimpleNamespace(snapshot_model=SimpleNamespace(snapshot_id="expected-child"))
            if child
            else None
        )

    def _publish_request(self, *_args: object, **_kwargs: object) -> None:
        return None

    def materialize(self, request: HistoryRequest, *_args: object, **_kwargs: object) -> object:
        return SimpleNamespace(symbol=request.symbol)

    def publish_initial_snapshot(self, *_args: object, **_kwargs: object) -> object:
        return SimpleNamespace(snapshot_manifest=SimpleNamespace(content_sha256="A" * 64))


@pytest.mark.parametrize(
    ("stage", "message"),
    [
        ("parent_window", "does not reproduce the frozen"),
        ("baseline_inventory", "parent raw inventory cannot be enumerated"),
        ("child_completion", "child completion was not retained"),
    ],
)
def test_new_entrypoint_rejects_inconsistent_publication_boundaries(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    stage: str,
    message: str,
) -> None:
    root = tmp_path / "project"
    target = root / "destination"
    origin = datetime(2026, 8, 27, 20, 0, tzinfo=UTC)
    parent_sessions = tuple(
        SimpleNamespace(
            session_date=(
                FROZEN_HISTORY_START
                if ordinal == 0
                else FROZEN_PARENT_CUTOFF
                if ordinal == FROZEN_PARENT_SESSION_COUNT - 1
                else FROZEN_HISTORY_START
            ),
            close_time=origin + timedelta(microseconds=ordinal),
        )
        for ordinal in range(FROZEN_PARENT_SESSION_COUNT)
    )
    child_session = SimpleNamespace(session_date=CUTOFF, close_time=origin + timedelta(days=1))
    sessions = (*parent_sessions, child_session)
    calendar_sessions = () if stage == "parent_window" else parent_sessions
    destinations: list[_EntrypointDestinationBoundary] = []

    def destination_factory(*_args: object, **_kwargs: object) -> object:
        destination = _EntrypointDestinationBoundary(
            target,
            child=bool(destinations),
        )
        destinations.append(destination)
        return destination

    baseline = SimpleNamespace(entries=())
    monkeypatch.setattr(rehearsal_module, "validate_project_root", lambda _root: root)
    monkeypatch.setattr(rehearsal_module, "_destination_path", lambda *_args: (target, False))
    monkeypatch.setattr(rehearsal_module, "_validated_sessions", lambda _cutoff: sessions)
    monkeypatch.setattr(rehearsal_module, "safe_read_bytes", lambda *_args: b"lock")
    monkeypatch.setattr(rehearsal_module, "_create_disposable_root", lambda *_args: target)
    monkeypatch.setattr(rehearsal_module, "xnys_sessions", lambda *_args: calendar_sessions)
    monkeypatch.setattr(rehearsal_module, "IncrementalRawDestination", destination_factory)
    monkeypatch.setattr(rehearsal_module, "_synthetic_pending", lambda *_args: object())
    monkeypatch.setattr(
        rehearsal_module,
        "inventory_raw_tree",
        lambda *_args: ((), (object(),) if stage == "baseline_inventory" else ()),
    )
    monkeypatch.setattr(rehearsal_module, "build_raw_vintage_inventory", lambda **_kwargs: baseline)
    monkeypatch.setattr(rehearsal_module, "build_raw_union_inventory", lambda **_kwargs: object())
    monkeypatch.setattr(
        rehearsal_module, "publish_versioned_raw_inventory", lambda *_args, **_kwargs: None
    )
    monkeypatch.setattr(
        rehearsal_module,
        "ImmutableManifestStore",
        lambda *_args: SimpleNamespace(publish=lambda _plan: object()),
    )
    monkeypatch.setattr(
        rehearsal_module, "ImmutableAttemptLedger", lambda *_args, **_kwargs: object()
    )
    monkeypatch.setattr(rehearsal_module, "SyntheticNoContactClient", lambda *_args: object())
    monkeypatch.setattr(
        rehearsal_module,
        "run_incremental_acquisition",
        lambda *_args, **_kwargs: SimpleNamespace(publication_id="changed-child"),
    )

    with pytest.raises((SourceConfigurationError, ImmutableWriteError), match=message):
        run_incremental_vintage(
            mode="REHEARSE",
            root=root,
            cutoff=CUTOFF,
            run_id=f"ir-i1-{stage}",
            destination="destination",
        )
