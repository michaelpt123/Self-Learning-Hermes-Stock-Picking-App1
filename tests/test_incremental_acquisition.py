"""Synthetic-only tests for the common IR-I1 incremental orchestration path."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import ValidationError

import mrie.sources.incremental_acquisition as incremental_acquisition_module
from mrie.errors import (
    ImmutableWriteError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceRequestError,
    SourceRetryExhaustedError,
    SourceSchemaError,
)
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    AdapterOutcome,
    EgressDisposition,
    ImmutableAttemptLedger,
    PublishedAttemptLedgerSummary,
    endpoint_identity_for,
)
from mrie.sources.incremental_acquisition import (
    IncrementalAcquisitionMode,
    IncrementalAcquisitionPlan,
    IncrementalDestinationMode,
    IncrementalRunResult,
    build_incremental_plan,
    run_incremental_acquisition,
)
from mrie.sources.models import HistoryRequest, SourceClientMode
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure, RetryPolicy
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from tests.support import create_governed_root

STARTED = datetime(2026, 9, 7, 5, 0, tzinfo=UTC)


@dataclass(slots=True)
class AdvancingClock:
    value: datetime = STARTED

    def __call__(self) -> datetime:
        result = self.value
        self.value += timedelta(microseconds=1)
        return result


@dataclass(frozen=True, slots=True)
class SyntheticPendingHistory:
    payload: bytes
    failure_kind: ProviderFailureKind | None = None
    schema_failure: bool = False

    def to_provider_page(self) -> bytes:
        if self.failure_kind is not None:
            raise ProviderRequestFailure(self.failure_kind)
        if self.schema_failure:
            raise SourceSchemaError("synthetic deferred schema failure")
        return self.payload


@dataclass(slots=True)
class SyntheticIncrementalClient:
    ledger: ImmutableAttemptLedger
    failures_before_success: int = 0
    local_pre_egress: bool = False
    failure_kind: ProviderFailureKind = ProviderFailureKind.TIMEOUT
    deferred_failure: bool = False
    deferred_schema_failure: bool = False
    failure_disposition: EgressDisposition | None = EgressDisposition.CONTACTED
    success_disposition: EgressDisposition = EgressDisposition.CONTACTED
    failure_symbols: tuple[str, ...] | None = None
    mode: SourceClientMode = SourceClientMode.SYNTHETIC_TEST
    calls: list[str] = field(default_factory=list)
    contacts: int = 0
    _attempts: dict[str, int] = field(default_factory=dict)

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> bytes | SyntheticPendingHistory:
        self.calls.append(request.symbol)
        attempt = self._attempts.get(request.symbol, 0) + 1
        self._attempts[request.symbol] = attempt
        if self.local_pre_egress and attempt <= self.failures_before_success:
            raise ProviderRequestFailure(ProviderFailureKind.TIMEOUT)
        egress = self.ledger.reserve_egress(
            adapter_reservation,
            endpoint_identity_for(request.symbol),
            adapter_reservation.reserved_at,
        )
        failing = attempt <= self.failures_before_success and (
            self.failure_symbols is None or request.symbol in self.failure_symbols
        )
        disposition = self.failure_disposition if failing else self.success_disposition
        if disposition is not None:
            self.ledger.record_egress_disposition(
                egress,
                disposition,
                recorded_at=adapter_reservation.reserved_at,
            )
            if disposition is EgressDisposition.CONTACTED:
                self.contacts += 1
        if failing:
            if self.deferred_failure:
                return SyntheticPendingHistory(
                    request.symbol.encode("ascii"),
                    failure_kind=self.failure_kind,
                )
            if self.deferred_schema_failure:
                return SyntheticPendingHistory(
                    request.symbol.encode("ascii"),
                    schema_failure=True,
                )
            raise ProviderRequestFailure(self.failure_kind)
        if self.deferred_failure or self.deferred_schema_failure:
            return SyntheticPendingHistory(request.symbol.encode("ascii"))
        return request.symbol.encode("ascii")


@dataclass(slots=True)
class SyntheticDestination:
    mode: IncrementalDestinationMode = IncrementalDestinationMode.SYNTHETIC
    symbols: list[str] = field(default_factory=list)
    attempts: list[str] = field(default_factory=list)
    completed_summary: PublishedAttemptLedgerSummary | None = None
    fail_publication: bool = False

    def publish_instrument(
        self,
        request: HistoryRequest,
        fetched: bytes | SyntheticPendingHistory,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> str:
        self.attempts.append(request.symbol)
        materialized = (
            fetched.to_provider_page() if isinstance(fetched, SyntheticPendingHistory) else fetched
        )
        assert materialized == request.symbol.encode("ascii")
        assert adapter_reservation.symbol == request.symbol
        if self.fail_publication:
            raise ImmutableWriteError("synthetic destination publication failure")
        self.symbols.append(request.symbol)
        return f"synthetic-{request.symbol}"

    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[str, ...],
        attempt_summary: PublishedAttemptLedgerSummary,
    ) -> str:
        assert plan.content_sha256 == attempt_summary.summary.plan_sha256
        assert len(publications) == 19
        self.completed_summary = attempt_summary
        return "synthetic-complete-publication"


@dataclass(slots=True)
class PreparedSyntheticDestination(SyntheticDestination):
    prepared: list[str] = field(default_factory=list)

    def prepare_attempt(
        self,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        assert adapter_reservation.symbol == request.symbol
        self.prepared.append(request.symbol)


class EmptyCompletionDestination(SyntheticDestination):
    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[str, ...],
        attempt_summary: PublishedAttemptLedgerSummary,
    ) -> str:
        del plan, publications, attempt_summary
        return ""


@dataclass(slots=True)
class FatalSyntheticClient:
    mode: SourceClientMode = SourceClientMode.SYNTHETIC_TEST

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> bytes:
        del request, adapter_reservation
        raise KeyboardInterrupt("synthetic interruption")


def _plan(
    mode: IncrementalAcquisitionMode = IncrementalAcquisitionMode.REHEARSE,
) -> IncrementalAcquisitionPlan:
    return build_incremental_plan(
        run_id=f"ir-i1-{mode.value.lower()}",
        mode=mode,
        start=date(2025, 1, 27),
        end=date(2026, 9, 5),
    )


def _ledger(tmp_path: Path, plan: IncrementalAcquisitionPlan) -> ImmutableAttemptLedger:
    root = create_governed_root(tmp_path / "project")
    return ImmutableAttemptLedger(
        root,
        root / "data/synthetic/incremental" / plan.run_id / "attempts",
        run_id=plan.run_id,
        plan_sha256=plan.content_sha256,
    )


def _run(
    plan: IncrementalAcquisitionPlan,
    *,
    ledger: ImmutableAttemptLedger,
    client: SyntheticIncrementalClient,
    destination: SyntheticDestination,
) -> IncrementalRunResult[str]:
    return run_incremental_acquisition(
        plan,
        client=client,
        destination=destination,
        ledger=ledger,
        retry_policy=RetryPolicy(3, 0.0, 0.0, 0.0),
        clock=AdvancingClock(),
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )


def test_plan_is_exact_ordered_and_deterministically_hashed() -> None:
    first = _plan()
    second = _plan()
    assert first == second
    assert first.canonical_bytes() == second.canonical_bytes()
    assert first.content_sha256 == second.content_sha256
    assert len(first.content_sha256) == 64
    assert tuple(request.symbol for request in first.requests) == CORE_UNIVERSE_SYMBOLS
    assert first.logical_request_count == 19
    assert first.max_adapter_attempts_per_symbol == 3
    assert first.max_adapter_attempts_total == 57
    assert first.max_http_egresses_total == 57


def test_rehearsal_executes_nineteen_requests_and_synthetic_publication(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger)
    destination = SyntheticDestination()

    result = _run(plan, ledger=ledger, client=client, destination=destination)

    assert result.completed_symbols == CORE_UNIVERSE_SYMBOLS
    assert result.plan_sha256 == plan.content_sha256
    assert result.publication_id == "synthetic-complete-publication"
    assert len(result.publications) == 19
    assert tuple(client.calls) == CORE_UNIVERSE_SYMBOLS
    assert client.contacts == 19
    assert destination.symbols == list(CORE_UNIVERSE_SYMBOLS)
    assert destination.completed_summary is result.attempt_summary
    assert result.attempt_summary.summary.complete is True
    assert result.attempt_summary.summary.adapter_reservation_count == 19
    assert result.attempt_summary.summary.egress_reservation_count == 19


def test_synthetic_no_contact_rehearsal_can_complete_without_consuming_authority(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        success_disposition=EgressDisposition.NO_CONTACT,
    )

    result = _run(
        plan,
        ledger=ledger,
        client=client,
        destination=SyntheticDestination(),
    )

    assert result.attempt_summary.summary.complete is True
    assert result.attempt_summary.summary.no_contact_count == 19
    assert result.attempt_summary.summary.contacted_count == 0
    assert result.attempt_summary.summary.authority_consumed is False


def test_rehearsal_supports_exact_fifty_seven_contacted_retry_attempts(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger, failures_before_success=2)
    destination = SyntheticDestination()

    result = _run(plan, ledger=ledger, client=client, destination=destination)

    assert len(client.calls) == client.contacts == 57
    assert result.attempt_summary.summary.adapter_reservation_count == 57
    assert result.attempt_summary.summary.adapter_outcome_count == 57
    assert result.attempt_summary.summary.egress_reservation_count == 57
    assert result.attempt_summary.summary.contacted_count == 57
    assert result.attempt_summary.summary.complete is True


def test_local_pre_egress_retries_count_outer_attempts_but_not_contacts(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        failures_before_success=2,
        local_pre_egress=True,
    )
    destination = SyntheticDestination()

    result = _run(plan, ledger=ledger, client=client, destination=destination)

    assert len(client.calls) == 57
    assert client.contacts == 19
    assert result.attempt_summary.summary.adapter_reservation_count == 57
    assert result.attempt_summary.summary.egress_reservation_count == 19
    assert result.attempt_summary.summary.contacted_count == 19


@pytest.mark.parametrize(
    ("deferred_failure", "deferred_schema_failure", "failure_kind"),
    [
        (True, False, ProviderFailureKind.THROTTLED),
        (True, False, ProviderFailureKind.MALFORMED),
        (False, True, ProviderFailureKind.TIMEOUT),
    ],
)
def test_deferred_http_or_materialization_failure_is_retried_before_success(
    tmp_path: Path,
    deferred_failure: bool,
    deferred_schema_failure: bool,
    failure_kind: ProviderFailureKind,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        failures_before_success=2,
        failure_kind=failure_kind,
        deferred_failure=deferred_failure,
        deferred_schema_failure=deferred_schema_failure,
        failure_symbols=("XLK",),
    )
    destination = SyntheticDestination()

    result = _run(plan, ledger=ledger, client=client, destination=destination)

    assert destination.attempts[:3] == ["XLK", "XLK", "XLK"]
    attempts = ledger.verified_adapter_attempts()
    assert [item.outcome.outcome for item in attempts[:3]] == [
        AdapterOutcome.RETRYABLE_FAILURE,
        AdapterOutcome.RETRYABLE_FAILURE,
        AdapterOutcome.SUCCEEDED,
    ]
    assert result.attempt_summary.summary.adapter_reservation_count == 21


def test_proven_no_contact_timeout_retries_with_truthful_dispositions(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        failures_before_success=2,
        failure_disposition=EgressDisposition.NO_CONTACT,
    )

    result = _run(
        plan,
        ledger=ledger,
        client=client,
        destination=SyntheticDestination(),
    )

    assert result.attempt_summary.summary.no_contact_count == 38
    assert result.attempt_summary.summary.contacted_count == 19
    assert result.attempt_summary.summary.contact_possible_count == 0


def test_unresolved_contact_is_conservative_and_never_retried(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        failures_before_success=1,
        failure_disposition=None,
    )

    with pytest.raises(SourceRequestError, match="cannot be retried safely"):
        _run(
            plan,
            ledger=ledger,
            client=client,
            destination=SyntheticDestination(),
        )

    assert client.calls == ["XLK"]
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.contact_possible_count == 1
    assert ledger.verified_adapter_attempts(require_complete=False)[0].outcome.outcome is (
        AdapterOutcome.TERMINAL_FAILURE
    )


def test_explicit_contact_possible_is_conservative_and_never_retried(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(
        ledger,
        failures_before_success=1,
        failure_disposition=EgressDisposition.CONTACT_POSSIBLE,
    )

    with pytest.raises(SourceRequestError, match="cannot be retried safely"):
        _run(
            plan,
            ledger=ledger,
            client=client,
            destination=SyntheticDestination(),
        )

    assert client.calls == ["XLK"]
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.contact_possible_count == 1
    assert ledger.verified_adapter_attempts(require_complete=False)[0].outcome.outcome is (
        AdapterOutcome.TERMINAL_FAILURE
    )


def test_destination_publication_failure_cannot_be_false_success_or_retry(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger)

    with pytest.raises(ImmutableWriteError, match="destination publication"):
        _run(
            plan,
            ledger=ledger,
            client=client,
            destination=SyntheticDestination(fail_publication=True),
        )

    assert client.calls == ["XLK"]
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.complete is False
    assert ledger.verified_adapter_attempts(require_complete=False)[0].outcome.outcome is (
        AdapterOutcome.TERMINAL_FAILURE
    )


def test_three_failures_stop_without_a_fourth_client_call_and_seal_failure(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger, failures_before_success=3)
    destination = SyntheticDestination()

    with pytest.raises(SourceRetryExhaustedError):
        _run(plan, ledger=ledger, client=client, destination=destination)

    assert client.calls == ["XLK", "XLK", "XLK"]
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.complete is False
    assert published.summary.adapter_reservation_count == 3
    assert published.summary.egress_reservation_count == 3
    with pytest.raises(ImmutableWriteError, match="sealed"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )


def test_run_mode_refuses_before_client_destination_or_ledger_event(tmp_path: Path) -> None:
    plan = _plan(IncrementalAcquisitionMode.RUN)
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger)
    destination = SyntheticDestination()

    with pytest.raises(SourceAccessNotAuthorizedError, match="validated and frozen"):
        _run(plan, ledger=ledger, client=client, destination=destination)

    assert client.calls == []
    assert destination.symbols == []
    assert not list((ledger.base_path / "adapter/reservations").glob("*.json"))
    assert not (ledger.base_path / "summary.json").exists()


def test_rehearsal_refuses_live_client_and_live_raw_destination(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    live_client = SyntheticIncrementalClient(ledger, mode=SourceClientMode.LIVE)
    destination = SyntheticDestination()
    with pytest.raises(SourceAccessNotAuthorizedError, match="synthetic client"):
        _run(plan, ledger=ledger, client=live_client, destination=destination)

    synthetic_client = SyntheticIncrementalClient(ledger)
    live_destination = SyntheticDestination(mode=IncrementalDestinationMode.LIVE_RAW)
    with pytest.raises(SourceAccessNotAuthorizedError, match="live raw destination"):
        _run(plan, ledger=ledger, client=synthetic_client, destination=live_destination)
    assert live_client.calls == synthetic_client.calls == []


def test_plan_hash_mismatch_refuses_before_client_call(tmp_path: Path) -> None:
    plan = _plan()
    root = create_governed_root(tmp_path / "project")
    ledger = ImmutableAttemptLedger(
        root,
        root / "data/synthetic/mismatch",
        run_id=plan.run_id,
        plan_sha256="B" * 64,
    )
    client = SyntheticIncrementalClient(ledger)

    with pytest.raises(ImmutableWriteError, match="exact acquisition plan"):
        _run(
            plan,
            ledger=ledger,
            client=client,
            destination=SyntheticDestination(),
        )
    assert client.calls == []


@pytest.mark.parametrize("run_id", ["", " padded", "_leading", "bad/path", "x" * 129])
def test_plan_rejects_invalid_run_id(run_id: str) -> None:
    payload = _plan().model_dump(mode="python")
    payload["run_id"] = run_id

    with pytest.raises(ValidationError, match="Incremental run identity is invalid"):
        IncrementalAcquisitionPlan.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field_name", "field_value", "message"),
    [
        ("schema_version", "mrie.incremental_acquisition_plan.v0", "schema version"),
        ("universe_version_id", "mrie.core19.v0", "universe identity"),
    ],
)
def test_plan_rejects_unapproved_frozen_identity(
    field_name: str,
    field_value: str,
    message: str,
) -> None:
    payload = _plan().model_dump(mode="python")
    payload[field_name] = field_value

    with pytest.raises(ValidationError, match=message):
        IncrementalAcquisitionPlan.model_validate(payload, strict=True)


def test_plan_rejects_mixed_history_windows() -> None:
    plan = _plan()
    requests = list(plan.requests)
    requests[1] = requests[1].model_copy(update={"end": date(2026, 9, 6)})

    with pytest.raises(ValidationError, match="one frozen history window"):
        IncrementalAcquisitionPlan.model_validate(
            {
                **plan.model_dump(mode="python"),
                "requests": tuple(requests),
            },
            strict=True,
        )


def test_plan_builder_rejects_non_enum_mode() -> None:
    with pytest.raises(SourceConfigurationError, match="mode is invalid"):
        build_incremental_plan(
            run_id="invalid-mode",
            mode=cast(IncrementalAcquisitionMode, "REHEARSE"),
            start=date(2025, 1, 27),
            end=date(2026, 9, 5),
        )


@pytest.mark.parametrize("authority_sha256", ["f" * 64, "A" * 63, "G" * 64])
def test_run_permit_issuer_rejects_invalid_authority_digest(
    authority_sha256: str,
) -> None:
    with pytest.raises(SourceAccessNotAuthorizedError, match="authority is invalid"):
        incremental_acquisition_module._issue_incremental_run_permit(
            _plan(IncrementalAcquisitionMode.RUN),
            authority_sha256=authority_sha256,
        )


def test_run_permit_issuer_requires_exact_run_plan() -> None:
    with pytest.raises(SourceAccessNotAuthorizedError, match="authority is invalid"):
        incremental_acquisition_module._issue_incremental_run_permit(
            _plan(),
            authority_sha256="A" * 64,
        )
    with pytest.raises(SourceAccessNotAuthorizedError, match="authority is invalid"):
        incremental_acquisition_module._issue_incremental_run_permit(
            cast(IncrementalAcquisitionPlan, object()),
            authority_sha256="A" * 64,
        )


def test_incremental_clock_rejects_naive_and_non_utc_values() -> None:
    with pytest.raises(SourceConfigurationError, match="timezone-aware"):
        incremental_acquisition_module._utc_now(lambda: datetime(2026, 9, 7, 12, 0))
    with pytest.raises(SourceConfigurationError, match="return UTC"):
        incremental_acquisition_module._utc_now(
            lambda: datetime(2026, 9, 7, 12, 0, tzinfo=timezone(timedelta(hours=-4)))
        )


def test_prepared_rehearsal_persists_every_request_before_fetch(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger)
    destination = PreparedSyntheticDestination()

    result = _run(plan, ledger=ledger, client=client, destination=destination)

    assert result.completed_symbols == CORE_UNIVERSE_SYMBOLS
    assert destination.prepared == list(CORE_UNIVERSE_SYMBOLS)


def test_rehearsal_rejects_run_permit_before_client_call(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger)

    with pytest.raises(SourceAccessNotAuthorizedError, match="cannot be supplied"):
        run_incremental_acquisition(
            plan,
            client=client,
            destination=SyntheticDestination(),
            ledger=ledger,
            retry_policy=RetryPolicy(3, 0.0, 0.0, 0.0),
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
            run_permit=cast(incremental_acquisition_module.IncrementalRunPermit, object()),
        )
    assert client.calls == []


@pytest.mark.parametrize(
    ("client_mode", "destination_mode", "expected"),
    [
        (SourceClientMode.SYNTHETIC_TEST, IncrementalDestinationMode.LIVE_RAW, "LIVE client"),
        (SourceClientMode.LIVE, IncrementalDestinationMode.SYNTHETIC, "live-raw"),
        (SourceClientMode.LIVE, IncrementalDestinationMode.LIVE_RAW, "pre-client"),
    ],
)
def test_valid_run_permit_still_requires_exact_live_boundaries(
    tmp_path: Path,
    client_mode: SourceClientMode,
    destination_mode: IncrementalDestinationMode,
    expected: str,
) -> None:
    plan = _plan(IncrementalAcquisitionMode.RUN)
    ledger = _ledger(tmp_path, plan)
    client = SyntheticIncrementalClient(ledger, mode=client_mode)
    destination = SyntheticDestination(mode=destination_mode)
    permit = incremental_acquisition_module._issue_incremental_run_permit(
        plan,
        authority_sha256="A" * 64,
    )

    with pytest.raises(SourceAccessNotAuthorizedError, match=expected):
        run_incremental_acquisition(
            plan,
            client=client,
            destination=destination,
            ledger=ledger,
            retry_policy=RetryPolicy(3, 0.0, 0.0, 0.0),
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
            run_permit=permit,
        )
    assert client.calls == []


def test_invalid_constructed_mode_and_retry_policy_fail_closed(tmp_path: Path) -> None:
    valid = _plan()
    invalid_mode = valid.model_copy(update={"mode": "OTHER"})
    first_ledger = _ledger(tmp_path / "mode", invalid_mode)
    with pytest.raises(SourceConfigurationError, match="mode is invalid"):
        _run(
            invalid_mode,
            ledger=first_ledger,
            client=SyntheticIncrementalClient(first_ledger),
            destination=SyntheticDestination(),
        )

    second_ledger = _ledger(tmp_path / "retry", valid)
    with pytest.raises(SourceConfigurationError, match="freeze three attempts"):
        run_incremental_acquisition(
            valid,
            client=SyntheticIncrementalClient(second_ledger),
            destination=SyntheticDestination(),
            ledger=second_ledger,
            retry_policy=RetryPolicy(2, 0.0, 0.0, 0.0),
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )


def test_non_plan_object_fails_before_other_boundaries(tmp_path: Path) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    with pytest.raises(SourceConfigurationError, match="plan is invalid"):
        run_incremental_acquisition(
            cast(IncrementalAcquisitionPlan, object()),
            client=SyntheticIncrementalClient(ledger),
            destination=SyntheticDestination(),
            ledger=ledger,
            retry_policy=RetryPolicy(3, 0.0, 0.0, 0.0),
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )


def test_executor_refuses_missing_success_reservation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    monkeypatch.setattr(
        incremental_acquisition_module,
        "execute_with_retry",
        lambda *_args, **_kwargs: "orphan-publication",
    )

    with pytest.raises(ImmutableWriteError, match="lacks one successful"):
        incremental_acquisition_module._fetch_and_publish_with_retry(
            plan.requests[0],
            1,
            client=SyntheticIncrementalClient(ledger),
            destination=SyntheticDestination(),
            ledger=ledger,
            retry_policy=RetryPolicy(3, 0.0, 0.0, 0.0),
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )


def test_invalid_completion_identity_is_rejected_after_full_materialization(
    tmp_path: Path,
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)

    with pytest.raises(ImmutableWriteError, match="invalid publication ID"):
        _run(
            plan,
            ledger=ledger,
            client=SyntheticIncrementalClient(ledger),
            destination=EmptyCompletionDestination(),
        )


@pytest.mark.parametrize(
    ("primary_is_fatal", "evidence_is_fatal", "expected_type"),
    [
        (True, False, KeyboardInterrupt),
        (False, True, KeyboardInterrupt),
        (False, False, ImmutableWriteError),
    ],
)
def test_dual_failure_preserves_fatal_exception_priority(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    primary_is_fatal: bool,
    evidence_is_fatal: bool,
    expected_type: type[BaseException],
) -> None:
    plan = _plan()
    ledger = _ledger(tmp_path, plan)
    if primary_is_fatal:
        client = cast(Any, FatalSyntheticClient())
    else:
        client = cast(
            Any,
            SyntheticIncrementalClient(
                ledger,
                failures_before_success=1,
                failure_kind=ProviderFailureKind.UNAUTHORIZED,
            ),
        )

    def fail_evidence(*_args: object, **_kwargs: object) -> PublishedAttemptLedgerSummary:
        if evidence_is_fatal:
            raise KeyboardInterrupt("synthetic evidence interruption")
        raise RuntimeError("synthetic evidence failure")

    monkeypatch.setattr(ImmutableAttemptLedger, "summarize", fail_evidence)

    with pytest.raises(expected_type):
        _run(
            plan,
            ledger=ledger,
            client=client,
            destination=SyntheticDestination(),
        )
