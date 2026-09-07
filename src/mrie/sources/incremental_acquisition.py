"""Offline IR-I1 orchestration for a future governed incremental vintage.

The generic orchestration path is deliberately dependency-injected.  Rehearsal
accepts only a synthetic client and a synthetic destination.  ``RUN`` is a named
future mode but remains fail-closed until a separately reviewed Tier 1 checkpoint
authorizes a frozen live invocation.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Final, Protocol, cast

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mrie.errors import (
    ImmutableWriteError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceRequestError,
    SourceResponseError,
)
from mrie.sources.attempt_ledger import (
    ADAPTER_ATTEMPTS_PER_SYMBOL,
    ADAPTER_ATTEMPTS_TOTAL,
    HTTP_EGRESSES_TOTAL,
    AdapterAttemptReservation,
    AdapterOutcome,
    AttemptLedgerRecoveryKind,
    EgressDisposition,
    ImmutableAttemptLedger,
    PublishedAttemptLedgerSummary,
    endpoint_identity_for,
)
from mrie.sources.models import HistoryRequest, SourceClientMode
from mrie.sources.retry import (
    ProviderFailureKind,
    ProviderRequestFailure,
    RetryPolicy,
    execute_with_retry,
)
from mrie.sources.universe import (
    CORE_UNIVERSE_SYMBOLS,
    CORE_UNIVERSE_VERSION_ID,
    validate_ordered_core_universe,
)

INCREMENTAL_PLAN_SCHEMA_VERSION: Final = "mrie.incremental_acquisition_plan.v1"
INCREMENTAL_RETRYABLE_FAILURE_KINDS: Final[frozenset[ProviderFailureKind]] = frozenset(
    {
        ProviderFailureKind.THROTTLED,
        ProviderFailureKind.TIMEOUT,
        ProviderFailureKind.MALFORMED,
    }
)
_RUN_PERMIT_SEAL: Final[object] = object()


class IncrementalAcquisitionMode(StrEnum):
    """Offline rehearsal and separately gated future live modes."""

    REHEARSE = "REHEARSE"
    RUN = "RUN"


class IncrementalDestinationMode(StrEnum):
    """Whether a destination is disposable or points at authoritative live raw."""

    SYNTHETIC = "SYNTHETIC"
    LIVE_RAW = "LIVE_RAW"


class IncrementalAcquisitionPlan(BaseModel):
    """Exact deterministic 19-request plan whose hash binds both ledgers."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: str = INCREMENTAL_PLAN_SCHEMA_VERSION
    run_id: str
    mode: IncrementalAcquisitionMode
    universe_version_id: str = CORE_UNIVERSE_VERSION_ID
    requests: tuple[HistoryRequest, ...]
    logical_request_count: int = Field(default=19, ge=19, le=19)
    max_adapter_attempts_per_symbol: int = Field(
        default=ADAPTER_ATTEMPTS_PER_SYMBOL,
        ge=ADAPTER_ATTEMPTS_PER_SYMBOL,
        le=ADAPTER_ATTEMPTS_PER_SYMBOL,
    )
    max_adapter_attempts_total: int = Field(
        default=ADAPTER_ATTEMPTS_TOTAL,
        ge=ADAPTER_ATTEMPTS_TOTAL,
        le=ADAPTER_ATTEMPTS_TOTAL,
    )
    max_http_egresses_total: int = Field(
        default=HTTP_EGRESSES_TOTAL,
        ge=HTTP_EGRESSES_TOTAL,
        le=HTTP_EGRESSES_TOTAL,
    )

    @field_validator("run_id")
    @classmethod
    def validate_run_id(cls, value: str) -> str:
        if (
            type(value) is not str
            or not value
            or len(value) > 128
            or value != value.strip()
            or not value[0].isalnum()
            or any(not (character.isalnum() or character in "._:-") for character in value)
        ):
            raise ValueError("Incremental run identity is invalid.")
        return value

    @model_validator(mode="after")
    def validate_frozen_plan(self) -> IncrementalAcquisitionPlan:
        if self.schema_version != INCREMENTAL_PLAN_SCHEMA_VERSION:
            raise ValueError("Incremental plan schema version is not approved.")
        if self.universe_version_id != CORE_UNIVERSE_VERSION_ID:
            raise ValueError("Incremental plan universe identity is not approved.")
        symbols = tuple(request.symbol for request in self.requests)
        validate_ordered_core_universe(symbols)
        first = self.requests[0]
        if any(
            request.start != first.start
            or request.end != first.end
            or request.interval != first.interval
            or request.auto_adjust is not first.auto_adjust
            or request.actions is not first.actions
            or request.prepost is not first.prepost
            or request.repair is not first.repair
            or request.keepna is not first.keepna
            for request in self.requests[1:]
        ):
            raise ValueError("Incremental requests do not share one frozen history window.")
        return self

    def canonical_bytes(self) -> bytes:
        """Return the exact sorted JSON bytes bound by the attempt ledgers."""
        return json.dumps(
            self.model_dump(mode="json"),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")

    @property
    def content_sha256(self) -> str:
        """Return the deterministic hash of this complete plan."""
        return hashlib.sha256(self.canonical_bytes()).hexdigest().upper()

    @property
    def plan_manifest_id(self) -> str:
        """Return the create-once raw-manifest identity for this exact plan."""
        return f"plan-{self.run_id}"


def build_incremental_plan(
    *,
    run_id: str,
    mode: IncrementalAcquisitionMode,
    start: date,
    end: date,
) -> IncrementalAcquisitionPlan:
    """Build the exact ordered 19-request full-overlap plan."""
    if not isinstance(mode, IncrementalAcquisitionMode):
        raise SourceConfigurationError("Incremental acquisition mode is invalid.")
    requests = tuple(
        HistoryRequest(symbol=symbol, start=start, end=end) for symbol in CORE_UNIVERSE_SYMBOLS
    )
    return IncrementalAcquisitionPlan(run_id=run_id, mode=mode, requests=requests)


class GovernedIncrementalHistoryClient[FetchT](Protocol):
    """Client boundary shared by synthetic rehearsal and a future frozen live run."""

    @property
    def mode(self) -> SourceClientMode: ...

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> FetchT:
        """Fetch after the outer reservation; reserve egress at the transport hook."""
        ...


class IncrementalDestination[FetchT, PublishedT](Protocol):
    """Injected publication boundary used by the same orchestration path."""

    @property
    def mode(self) -> IncrementalDestinationMode: ...

    def publish_instrument(
        self,
        request: HistoryRequest,
        fetched: FetchT,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PublishedT:
        """Fully materialize, validate, and publish one attempt create-once."""
        ...

    def publish_complete(
        self,
        plan: IncrementalAcquisitionPlan,
        publications: tuple[PublishedT, ...],
        attempt_summary: PublishedAttemptLedgerSummary,
    ) -> str:
        """Publish the final result last and return its secret-free identity."""
        ...


class PreparedIncrementalDestination[FetchT, PublishedT](
    IncrementalDestination[FetchT, PublishedT],
    Protocol,
):
    """Pre-client evidence boundary shared by rehearsal and a frozen live run."""

    def prepare_attempt(
        self,
        request: HistoryRequest,
        *,
        adapter_reservation: AdapterAttemptReservation,
    ) -> None:
        """Persist the request identity before the selected client is invoked."""
        ...


@dataclass(frozen=True, slots=True)
class IncrementalRunPermit:
    """Opaque in-process capability issued only after the frozen IR-R1 gate passes."""

    run_id: str
    plan_sha256: str
    authority_sha256: str
    _seal: object


def _issue_incremental_run_permit(
    plan: IncrementalAcquisitionPlan,
    *,
    authority_sha256: str,
) -> IncrementalRunPermit:
    """Issue the narrow capability consumed by the common acquisition executor."""
    if (
        type(plan) is not IncrementalAcquisitionPlan
        or plan.mode is not IncrementalAcquisitionMode.RUN
        or type(authority_sha256) is not str
        or len(authority_sha256) != 64
        or any(character not in "0123456789ABCDEF" for character in authority_sha256)
    ):
        raise SourceAccessNotAuthorizedError("The frozen IR-R1 authority is invalid.")
    return IncrementalRunPermit(
        run_id=plan.run_id,
        plan_sha256=plan.content_sha256,
        authority_sha256=authority_sha256,
        _seal=_RUN_PERMIT_SEAL,
    )


def _validate_incremental_run_permit(
    plan: IncrementalAcquisitionPlan,
    permit: IncrementalRunPermit | None,
) -> None:
    if (
        type(permit) is not IncrementalRunPermit
        or permit._seal is not _RUN_PERMIT_SEAL
        or permit.run_id != plan.run_id
        or permit.plan_sha256 != plan.content_sha256
        or len(permit.authority_sha256) != 64
    ):
        raise SourceAccessNotAuthorizedError(
            "RUN requires the exact validated and frozen IR-R1 authority manifest."
        )


@dataclass(frozen=True, slots=True)
class IncrementalRunResult[PublishedT]:
    """Terminal result of the common rehearsal/future-run orchestration path."""

    plan_sha256: str
    completed_symbols: tuple[str, ...]
    publications: tuple[PublishedT, ...]
    attempt_summary: PublishedAttemptLedgerSummary
    publication_id: str


def _utc_now(clock: Callable[[], datetime]) -> datetime:
    value = clock()
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None:
        raise SourceConfigurationError("Incremental acquisition clock must be timezone-aware.")
    if offset.total_seconds() != 0:
        raise SourceConfigurationError("Incremental acquisition clock must return UTC.")
    return value.astimezone(UTC)


def _failure_outcome(
    ledger: ImmutableAttemptLedger,
    reservation: AdapterAttemptReservation,
    exc: BaseException,
) -> tuple[AdapterOutcome, str]:
    if not ledger.has_egress_reservation(reservation):
        return AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE, "LOCAL_PRE_EGRESS_FAILURE"
    disposition = ledger.egress_disposition_for(reservation)
    if disposition is None or disposition is EgressDisposition.CONTACT_POSSIBLE:
        return AdapterOutcome.TERMINAL_FAILURE, "CONTACT_POSSIBLE_FAILURE"
    if type(exc) is ProviderRequestFailure and exc.kind in INCREMENTAL_RETRYABLE_FAILURE_KINDS:
        return AdapterOutcome.RETRYABLE_FAILURE, f"PROVIDER_{exc.kind.value}"
    return AdapterOutcome.TERMINAL_FAILURE, "CONTACTED_OR_RESERVED_FAILURE"


def _retry_exception(exc: BaseException) -> BaseException:
    """Normalize provider response/materialization failures for governed retry."""
    if type(exc) is ProviderRequestFailure:
        return exc
    if isinstance(exc, SourceResponseError):
        return ProviderRequestFailure(ProviderFailureKind.MALFORMED)
    return exc


def _fetch_and_publish_with_retry[FetchT, PublishedT](
    request: HistoryRequest,
    logical_ordinal: int,
    *,
    client: GovernedIncrementalHistoryClient[FetchT],
    destination: IncrementalDestination[FetchT, PublishedT],
    ledger: ImmutableAttemptLedger,
    retry_policy: RetryPolicy,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
    prepare_attempt: Callable[[HistoryRequest, AdapterAttemptReservation], None] | None = None,
    require_success_contacted: bool = False,
) -> tuple[PublishedT, AdapterAttemptReservation]:
    successful_reservation: list[AdapterAttemptReservation] = []
    attempts_already_used = ledger.adapter_attempt_count_for(request.symbol)
    remaining_attempts = ADAPTER_ATTEMPTS_PER_SYMBOL - attempts_already_used
    if remaining_attempts < 1:
        raise ImmutableWriteError(
            "Incremental logical request exhausted its frozen adapter-attempt ceiling."
        )
    effective_policy = RetryPolicy(
        max_attempts=remaining_attempts,
        base_backoff_seconds=retry_policy.base_backoff_seconds,
        max_backoff_seconds=retry_policy.max_backoff_seconds,
        jitter_seconds=retry_policy.jitter_seconds,
    )

    def attempt() -> PublishedT:
        reservation = ledger.reserve_adapter(
            symbol=request.symbol,
            logical_request_ordinal=logical_ordinal,
            endpoint_identity=endpoint_identity_for(request.symbol),
            started_at=_utc_now(clock),
        )
        try:
            if prepare_attempt is not None:
                prepare_attempt(request, reservation)
            fetched = client.fetch_governed(request, reservation)
            if (
                require_success_contacted
                and ledger.egress_disposition_for(reservation) is not EgressDisposition.CONTACTED
            ):
                raise SourceAccessNotAuthorizedError(
                    "A successful IR-R1 RUN fetch must bind exact CONTACTED evidence."
                )
            publication = destination.publish_instrument(
                request,
                fetched,
                adapter_reservation=reservation,
            )
        except BaseException as exc:
            retry_exc = _retry_exception(exc)
            outcome, detail_code = _failure_outcome(ledger, reservation, retry_exc)
            ledger.record_adapter_outcome(
                reservation,
                outcome,
                detail_code=detail_code,
                recorded_at=_utc_now(clock),
            )
            if (
                outcome
                not in {
                    AdapterOutcome.RETRYABLE_FAILURE,
                    AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
                }
                and type(retry_exc) is ProviderRequestFailure
                and retry_exc.kind in INCREMENTAL_RETRYABLE_FAILURE_KINDS
            ):
                raise SourceRequestError(
                    "Incremental provider attempt cannot be retried safely."
                ) from exc
            if retry_exc is exc:
                raise
            raise retry_exc from exc
        ledger.record_adapter_outcome(
            reservation,
            AdapterOutcome.SUCCEEDED,
            detail_code="MATERIALIZED_AND_PUBLISHED",
            recorded_at=_utc_now(clock),
        )
        successful_reservation.append(reservation)
        return publication

    publication = execute_with_retry(
        attempt,
        policy=effective_policy,
        sleep=sleep,
        jitter_fraction=jitter_fraction,
        retryable_failure_kinds=INCREMENTAL_RETRYABLE_FAILURE_KINDS,
    )
    if len(successful_reservation) != 1:
        raise ImmutableWriteError(
            "Incremental logical request lacks one successful adapter reservation."
        )
    return publication, successful_reservation[0]


def run_incremental_acquisition[FetchT, PublishedT](
    plan: IncrementalAcquisitionPlan,
    *,
    client: GovernedIncrementalHistoryClient[FetchT],
    destination: IncrementalDestination[FetchT, PublishedT],
    ledger: ImmutableAttemptLedger,
    retry_policy: RetryPolicy,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
    run_permit: IncrementalRunPermit | None = None,
) -> IncrementalRunResult[PublishedT]:
    """Run rehearsal or one separately gated RUN through the same exact executor."""
    if not isinstance(plan, IncrementalAcquisitionPlan):
        raise SourceConfigurationError("Incremental acquisition plan is invalid.")
    prepare_attempt: Callable[[HistoryRequest, AdapterAttemptReservation], None] | None = None
    if plan.mode is IncrementalAcquisitionMode.REHEARSE:
        if run_permit is not None:
            raise SourceAccessNotAuthorizedError(
                "A live RUN permit cannot be supplied to a rehearsal."
            )
        if client.mode is not SourceClientMode.SYNTHETIC_TEST:
            raise SourceAccessNotAuthorizedError(
                "IR-I1 rehearsal requires a synthetic client with no network capability."
            )
        if destination.mode is not IncrementalDestinationMode.SYNTHETIC:
            raise SourceAccessNotAuthorizedError(
                "IR-I1 rehearsal cannot use a live raw destination."
            )
        rehearsal_candidate = getattr(destination, "prepare_attempt", None)
        if callable(rehearsal_candidate):
            prepared_rehearsal = cast(
                PreparedIncrementalDestination[FetchT, PublishedT], destination
            )

            def prepare_rehearsal_attempt(
                request: HistoryRequest,
                reservation: AdapterAttemptReservation,
            ) -> None:
                prepared_rehearsal.prepare_attempt(
                    request,
                    adapter_reservation=reservation,
                )

            prepare_attempt = prepare_rehearsal_attempt
    elif plan.mode is IncrementalAcquisitionMode.RUN:
        _validate_incremental_run_permit(plan, run_permit)
        if client.mode is not SourceClientMode.LIVE:
            raise SourceAccessNotAuthorizedError("IR-R1 RUN requires the frozen LIVE client.")
        if destination.mode is not IncrementalDestinationMode.LIVE_RAW:
            raise SourceAccessNotAuthorizedError(
                "IR-R1 RUN requires the frozen live-raw publication boundary."
            )
        candidate = getattr(destination, "prepare_attempt", None)
        if not callable(candidate):
            raise SourceAccessNotAuthorizedError(
                "IR-R1 RUN destination lacks the required pre-client request boundary."
            )
        prepared_run = cast(PreparedIncrementalDestination[FetchT, PublishedT], destination)

        def prepare_run_attempt(
            request: HistoryRequest,
            reservation: AdapterAttemptReservation,
        ) -> None:
            prepared_run.prepare_attempt(
                request,
                adapter_reservation=reservation,
            )

        prepare_attempt = prepare_run_attempt
    else:
        raise SourceConfigurationError("Incremental acquisition mode is invalid.")
    if retry_policy.max_attempts != ADAPTER_ATTEMPTS_PER_SYMBOL:
        raise SourceConfigurationError("Incremental retry policy must freeze three attempts.")
    if ledger.run_id != plan.run_id or ledger.plan_sha256 != plan.content_sha256:
        raise ImmutableWriteError("Attempt ledger does not bind the exact acquisition plan.")

    validate_ordered_core_universe(tuple(request.symbol for request in plan.requests))
    publications: list[PublishedT] = []
    completed: list[str] = []
    try:
        for logical_ordinal, request in enumerate(plan.requests, start=1):
            publication, _successful_reservation = _fetch_and_publish_with_retry(
                request,
                logical_ordinal,
                client=client,
                destination=destination,
                ledger=ledger,
                retry_policy=retry_policy,
                clock=clock,
                sleep=sleep,
                jitter_fraction=jitter_fraction,
                prepare_attempt=prepare_attempt,
                require_success_contacted=(plan.mode is IncrementalAcquisitionMode.RUN),
            )
            publications.append(publication)
            completed.append(request.symbol)
    except BaseException as primary:
        try:
            recovery = ledger.recovery_state()
            should_seal = not (
                plan.mode is IncrementalAcquisitionMode.RUN
                and recovery.kind
                in {
                    AttemptLedgerRecoveryKind.EMPTY,
                    AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT,
                }
            )
            if should_seal:
                ledger.summarize(require_complete=False, recorded_at=_utc_now(clock))
        except BaseException as evidence_failure:
            if not isinstance(primary, Exception):
                primary.add_note("Terminal incremental-attempt evidence also failed to publish.")
                raise primary from evidence_failure
            if not isinstance(evidence_failure, Exception):
                evidence_failure.add_note(
                    "An ordinary incremental acquisition failure preceded this evidence failure."
                )
                raise evidence_failure from primary
            raise ImmutableWriteError(
                "Incremental acquisition and terminal evidence publication both failed."
            ) from evidence_failure
        raise

    summary = ledger.summarize(require_complete=True, recorded_at=_utc_now(clock))
    publication_id = destination.publish_complete(plan, tuple(publications), summary)
    if type(publication_id) is not str or not publication_id:
        raise ImmutableWriteError("Incremental destination returned an invalid publication ID.")
    return IncrementalRunResult(
        plan_sha256=plan.content_sha256,
        completed_symbols=tuple(completed),
        publications=tuple(publications),
        attempt_summary=summary,
        publication_id=publication_id,
    )
