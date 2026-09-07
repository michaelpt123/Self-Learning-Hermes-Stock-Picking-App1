"""Durable dual-ledger evidence for governed incremental source attempts.

The adapter ledger is intentionally outside the network client.  It counts every
retry-executor invocation, including attempts that fail locally before egress.  The
egress ledger is reserved separately at the final project-controlled transport hook.
Every record is canonical JSON written create-once through MRIE's governed writer.
"""

from __future__ import annotations

import hashlib
import json
import re
import stat
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from itertools import pairwise
from pathlib import Path
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from mrie.errors import GovernedFileError, ImmutableWriteError, PathContainmentError
from mrie.paths import (
    ensure_governed_directory,
    governed_lexical_path,
    hold_governed_directory_inventory,
    is_reparse_stat,
    safe_read_bytes,
    safe_write_new_bytes,
    validate_project_root,
)
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS

ADAPTER_ATTEMPTS_PER_SYMBOL: Final = 3
ADAPTER_ATTEMPTS_TOTAL: Final = 57
HTTP_EGRESSES_TOTAL: Final = 57
ATTEMPT_LEDGER_SCHEMA_VERSION: Final = "mrie.incremental_attempt_ledger.v1"
ATTEMPT_SUMMARY_SCHEMA_VERSION: Final = "mrie.incremental_attempt_summary.v1"

_SHA256_PATTERN: Final = re.compile(r"^[A-F0-9]{64}$")
_IDENTIFIER_PATTERN: Final = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_DETAIL_CODE_PATTERN: Final = re.compile(r"^[A-Z0-9][A-Z0-9_:-]{0,63}$")
_ADAPTER_RESERVATION_PATTERN: Final = re.compile(r"adapter/reservations/(\d{6})\.json")
_ADAPTER_OUTCOME_PATTERN: Final = re.compile(r"adapter/outcomes/(\d{6})\.json")
_EGRESS_RESERVATION_PATTERN: Final = re.compile(r"egress/reservations/(\d{6})\.json")
_EGRESS_DISPOSITION_PATTERN: Final = re.compile(r"egress/dispositions/(\d{6})\.json")
_EXPECTED_DIRECTORIES: Final = frozenset(
    {
        "adapter",
        "adapter/reservations",
        "adapter/outcomes",
        "egress",
        "egress/reservations",
        "egress/dispositions",
    }
)


class EgressDisposition(StrEnum):
    """Final evidence for one durably reserved lower-level transport crossing."""

    CONTACTED = "CONTACTED"
    NO_CONTACT = "NO_CONTACT"
    CONTACT_POSSIBLE = "CONTACT_POSSIBLE"


class AttemptLedgerRecoveryKind(StrEnum):
    """Fail-closed restart classification derived only from immutable ledger bytes."""

    EMPTY = "EMPTY"
    SEALED_COMPLETE = "SEALED_COMPLETE"
    SEALED_INCOMPLETE = "SEALED_INCOMPLETE"
    UNSEALED_COMPLETE = "UNSEALED_COMPLETE"
    RESUMABLE_NO_CONTACT = "RESUMABLE_NO_CONTACT"
    EXHAUSTED_NO_CONTACT = "EXHAUSTED_NO_CONTACT"
    CONTACT_OR_UNKNOWN = "CONTACT_OR_UNKNOWN"


class AdapterOutcome(StrEnum):
    """Secret-free terminal classification of one outer adapter attempt."""

    SUCCEEDED = "SUCCEEDED"
    RETRYABLE_FAILURE = "RETRYABLE_FAILURE"
    TERMINAL_FAILURE = "TERMINAL_FAILURE"
    LOCAL_PRE_EGRESS_FAILURE = "LOCAL_PRE_EGRESS_FAILURE"


def endpoint_identity_for(symbol: str) -> str:
    """Return the only secret-free endpoint identity accepted by this ledger."""
    if type(symbol) is not str or symbol not in CORE_UNIVERSE_SYMBOLS:
        raise ValueError("The attempt symbol is outside mrie.core19.v1.")
    return f"https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"


def _canonical_json_bytes(value: BaseModel | dict[str, object]) -> bytes:
    document = value.model_dump(mode="json") if isinstance(value, BaseModel) else value
    return json.dumps(
        document,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _stable_id(prefix: str, fields: dict[str, object]) -> str:
    digest = hashlib.sha256(_canonical_json_bytes(fields)).hexdigest().lower()
    return f"{prefix}-{digest[:24]}"


def _validate_utc(value: datetime) -> datetime:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None:
        raise ValueError("Attempt-ledger timestamps must be timezone-aware.")
    if offset.total_seconds() != 0:
        raise ValueError("Attempt-ledger timestamps must be recorded in UTC.")
    return value.astimezone(UTC)


class _LedgerModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    @field_validator("run_id", check_fields=False)
    @classmethod
    def validate_run_id(cls, value: str) -> str:
        if _IDENTIFIER_PATTERN.fullmatch(value) is None:
            raise ValueError("Attempt-ledger run identity is invalid.")
        return value

    @field_validator("plan_sha256", check_fields=False)
    @classmethod
    def validate_plan_sha256(cls, value: str) -> str:
        if _SHA256_PATTERN.fullmatch(value) is None:
            raise ValueError("Attempt-ledger plan SHA-256 is invalid.")
        return value


class AdapterAttemptReservation(_LedgerModel):
    """Create-once reservation made before one network-capable client invocation."""

    schema_version: Literal["mrie.incremental_adapter_attempt.v1"] = (
        "mrie.incremental_adapter_attempt.v1"
    )
    reservation_id: str
    run_id: str
    plan_sha256: str
    symbol: str
    logical_request_ordinal: int = Field(ge=1, le=19)
    symbol_attempt_ordinal: int = Field(ge=1, le=ADAPTER_ATTEMPTS_PER_SYMBOL)
    adapter_attempt_ordinal: int = Field(ge=1, le=ADAPTER_ATTEMPTS_TOTAL)
    endpoint_identity: str
    reserved_at: datetime

    @field_validator("reservation_id")
    @classmethod
    def validate_reservation_id(cls, value: str) -> str:
        if not value.startswith("adapter-attempt-") or _IDENTIFIER_PATTERN.fullmatch(value) is None:
            raise ValueError("Adapter reservation identity is invalid.")
        return value

    @field_validator("reserved_at")
    @classmethod
    def validate_reserved_at(cls, value: datetime) -> datetime:
        return _validate_utc(value)


class AdapterOutcomeRecord(_LedgerModel):
    """Create-once outcome paired to one adapter reservation."""

    schema_version: Literal["mrie.incremental_adapter_outcome.v1"] = (
        "mrie.incremental_adapter_outcome.v1"
    )
    reservation_id: str
    run_id: str
    plan_sha256: str
    adapter_attempt_ordinal: int = Field(ge=1, le=ADAPTER_ATTEMPTS_TOTAL)
    outcome: AdapterOutcome
    detail_code: str | None = None
    recorded_at: datetime

    @field_validator("detail_code")
    @classmethod
    def validate_detail_code(cls, value: str | None) -> str | None:
        if value is not None and _DETAIL_CODE_PATTERN.fullmatch(value) is None:
            raise ValueError("Adapter outcome detail code is invalid.")
        return value

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value: datetime) -> datetime:
        return _validate_utc(value)


class EgressReservation(_LedgerModel):
    """Create-once reservation made directly before one lower-level transport call."""

    schema_version: Literal["mrie.incremental_egress_reservation.v1"] = (
        "mrie.incremental_egress_reservation.v1"
    )
    reservation_id: str
    run_id: str
    plan_sha256: str
    adapter_reservation_id: str
    symbol: str
    endpoint_identity: str
    actual_http_ordinal: int = Field(ge=1, le=HTTP_EGRESSES_TOTAL)
    safe_url: str
    reserved_at: datetime

    @field_validator("reservation_id")
    @classmethod
    def validate_reservation_id(cls, value: str) -> str:
        if not value.startswith("http-egress-") or _IDENTIFIER_PATTERN.fullmatch(value) is None:
            raise ValueError("Egress reservation identity is invalid.")
        return value

    @field_validator("reserved_at")
    @classmethod
    def validate_reserved_at(cls, value: datetime) -> datetime:
        return _validate_utc(value)


class EgressDispositionRecord(_LedgerModel):
    """Create-once disposition paired to one egress reservation."""

    schema_version: Literal["mrie.incremental_egress_disposition.v1"] = (
        "mrie.incremental_egress_disposition.v1"
    )
    reservation_id: str
    run_id: str
    plan_sha256: str
    actual_http_ordinal: int = Field(ge=1, le=HTTP_EGRESSES_TOTAL)
    disposition: EgressDisposition
    recorded_at: datetime

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value: datetime) -> datetime:
        return _validate_utc(value)


class SymbolAdapterCount(_LedgerModel):
    """One ordered per-symbol count in a terminal summary."""

    symbol: str
    logical_request_ordinal: int = Field(ge=1, le=19)
    adapter_attempt_count: int = Field(ge=0, le=ADAPTER_ATTEMPTS_PER_SYMBOL)


class AttemptLedgerSummary(_LedgerModel):
    """Canonical terminal reconciliation of both immutable event streams."""

    schema_version: Literal["mrie.incremental_attempt_summary.v1"] = (
        "mrie.incremental_attempt_summary.v1"
    )
    summary_id: str
    run_id: str
    plan_sha256: str
    adapter_event_count: int = Field(ge=0)
    adapter_event_byte_count: int = Field(ge=0)
    adapter_event_aggregate_sha256: str
    adapter_reservation_count: int = Field(ge=0, le=ADAPTER_ATTEMPTS_TOTAL)
    adapter_outcome_count: int = Field(ge=0, le=ADAPTER_ATTEMPTS_TOTAL)
    egress_event_count: int = Field(ge=0)
    egress_event_byte_count: int = Field(ge=0)
    egress_event_aggregate_sha256: str
    egress_reservation_count: int = Field(ge=0, le=HTTP_EGRESSES_TOTAL)
    egress_disposition_count: int = Field(ge=0, le=HTTP_EGRESSES_TOTAL)
    logical_request_count: int = Field(ge=0, le=19)
    per_symbol_adapter_counts: tuple[SymbolAdapterCount, ...]
    contacted_count: int = Field(ge=0, le=HTTP_EGRESSES_TOTAL)
    no_contact_count: int = Field(ge=0, le=HTTP_EGRESSES_TOTAL)
    contact_possible_count: int = Field(ge=0, le=HTTP_EGRESSES_TOTAL)
    authority_consumed: bool
    complete: bool
    recorded_at: datetime

    @field_validator("summary_id")
    @classmethod
    def validate_summary_id(cls, value: str) -> str:
        if not value.startswith("attempt-summary-") or _IDENTIFIER_PATTERN.fullmatch(value) is None:
            raise ValueError("Attempt summary identity is invalid.")
        return value

    @field_validator("adapter_event_aggregate_sha256", "egress_event_aggregate_sha256")
    @classmethod
    def validate_aggregate_sha256(cls, value: str) -> str:
        if _SHA256_PATTERN.fullmatch(value) is None:
            raise ValueError("Attempt summary aggregate SHA-256 is invalid.")
        return value

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value: datetime) -> datetime:
        return _validate_utc(value)


@dataclass(frozen=True, slots=True)
class PublishedAttemptLedgerSummary:
    """Verified create-once summary publication and its exact byte identity."""

    summary: AttemptLedgerSummary
    path: Path
    content_sha256: str
    byte_count: int


@dataclass(frozen=True, slots=True)
class VerifiedAdapterAttempt:
    """One fully reconciled adapter reservation, outcome, and egress result."""

    reservation: AdapterAttemptReservation
    outcome: AdapterOutcomeRecord
    egress_reservation: EgressReservation | None
    egress_disposition: EgressDispositionRecord | None


@dataclass(frozen=True, slots=True)
class AttemptLedgerRecoveryState:
    """Minimal restart facts that never expose a capability to bypass the ledger."""

    kind: AttemptLedgerRecoveryKind
    adapter_reservation_count: int
    adapter_outcome_count: int
    egress_reservation_count: int
    egress_disposition_count: int


@dataclass(frozen=True, slots=True)
class _LedgerState:
    adapters: tuple[AdapterAttemptReservation, ...]
    outcomes: tuple[AdapterOutcomeRecord, ...]
    egresses: tuple[EgressReservation, ...]
    dispositions: tuple[EgressDispositionRecord, ...]
    event_payloads: tuple[tuple[str, bytes], ...]
    summary: AttemptLedgerSummary | None


def _aggregate(payloads: tuple[tuple[str, bytes], ...]) -> tuple[int, int, str]:
    digest = hashlib.sha256()
    byte_count = 0
    for relative_path, payload in sorted(payloads, key=lambda item: item[0]):
        content_sha256 = hashlib.sha256(payload).hexdigest().upper()
        digest.update(relative_path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(len(payload)).encode("ascii"))
        digest.update(b"\0")
        digest.update(content_sha256.encode("ascii"))
        digest.update(b"\n")
        byte_count += len(payload)
    return len(payloads), byte_count, digest.hexdigest().upper()


class ImmutableAttemptLedger:
    """Append-only, fail-before-call adapter and HTTP-egress evidence ledger."""

    def __init__(
        self,
        root: Path,
        base_path: Path,
        *,
        run_id: str,
        plan_sha256: str,
        create_missing_directories: bool = True,
    ) -> None:
        if _IDENTIFIER_PATTERN.fullmatch(run_id) is None:
            raise ImmutableWriteError("Attempt-ledger run identity is invalid.")
        if _SHA256_PATTERN.fullmatch(plan_sha256) is None:
            raise ImmutableWriteError("Attempt-ledger plan SHA-256 is invalid.")
        if type(create_missing_directories) is not bool:
            raise ImmutableWriteError("Attempt-ledger creation mode is invalid.")
        try:
            self._root = validate_project_root(root)
            self._base = governed_lexical_path(base_path, self._root)
            self._run_id = run_id
            self._plan_sha256 = plan_sha256
            if create_missing_directories:
                for relative in sorted(_EXPECTED_DIRECTORIES):
                    ensure_governed_directory(self._base / Path(relative), self._root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot initialize the governed attempt ledger.") from exc
        self._state = self._load_state()

    @property
    def run_id(self) -> str:
        return self._run_id

    @property
    def plan_sha256(self) -> str:
        return self._plan_sha256

    @property
    def base_path(self) -> Path:
        return self._base

    def _parse_event(self, relative: str, payload: bytes) -> BaseModel:
        patterns: tuple[tuple[re.Pattern[str], type[BaseModel]], ...] = (
            (_ADAPTER_RESERVATION_PATTERN, AdapterAttemptReservation),
            (_ADAPTER_OUTCOME_PATTERN, AdapterOutcomeRecord),
            (_EGRESS_RESERVATION_PATTERN, EgressReservation),
            (_EGRESS_DISPOSITION_PATTERN, EgressDispositionRecord),
        )
        model_type: type[BaseModel] | None = None
        path_ordinal: int | None = None
        for pattern, candidate in patterns:
            matched = pattern.fullmatch(relative)
            if matched is not None:
                model_type = candidate
                path_ordinal = int(matched.group(1))
                break
        if model_type is None or path_ordinal is None:
            raise ImmutableWriteError("Attempt ledger contains an unapproved event path.")
        try:
            model = model_type.model_validate_json(payload, strict=True)
        except (ValidationError, ValueError) as exc:
            raise ImmutableWriteError("Attempt ledger contains an invalid event.") from exc
        if _canonical_json_bytes(model) != payload:
            raise ImmutableWriteError("Attempt ledger event is not canonical JSON.")
        event_ordinal = getattr(
            model,
            "adapter_attempt_ordinal",
            getattr(model, "actual_http_ordinal", None),
        )
        if event_ordinal != path_ordinal:
            raise ImmutableWriteError("Attempt ledger event ordinal does not match its path.")
        if (
            getattr(model, "run_id", None) != self._run_id
            or getattr(model, "plan_sha256", None) != self._plan_sha256
        ):
            raise ImmutableWriteError("Attempt ledger event has foreign run or plan lineage.")
        return model

    def _load_state(self) -> _LedgerState:
        adapters: list[AdapterAttemptReservation] = []
        outcomes: list[AdapterOutcomeRecord] = []
        egresses: list[EgressReservation] = []
        dispositions: list[EgressDispositionRecord] = []
        payloads: list[tuple[str, bytes]] = []
        summary: AttemptLedgerSummary | None = None
        seen_directories: set[str] = set()
        try:
            with hold_governed_directory_inventory(
                self._base,
                self._root,
                recursive=True,
                hold_regular_files=True,
            ) as entries:
                for entry in entries:
                    relative = entry.path.relative_to(self._base).as_posix()
                    if is_reparse_stat(entry.stat_result):
                        raise ImmutableWriteError("Attempt ledger contains a reparse point.")
                    if stat.S_ISDIR(entry.stat_result.st_mode):
                        if relative not in _EXPECTED_DIRECTORIES:
                            raise ImmutableWriteError(
                                "Attempt ledger contains an unapproved directory."
                            )
                        seen_directories.add(relative)
                        continue
                    if (
                        not stat.S_ISREG(entry.stat_result.st_mode)
                        or entry.stat_result.st_nlink != 1
                    ):
                        raise ImmutableWriteError(
                            "Attempt ledger contains a non-unique regular file."
                        )
                    payload = safe_read_bytes(entry.path, self._root)
                    if relative == "summary.json":
                        try:
                            parsed_summary = AttemptLedgerSummary.model_validate_json(
                                payload, strict=True
                            )
                        except (ValidationError, ValueError) as exc:
                            raise ImmutableWriteError(
                                "Attempt ledger contains an invalid summary."
                            ) from exc
                        if _canonical_json_bytes(parsed_summary) != payload:
                            raise ImmutableWriteError(
                                "Attempt ledger summary is not canonical JSON."
                            )
                        if summary is not None:
                            raise ImmutableWriteError("Attempt ledger has duplicate summaries.")
                        summary = parsed_summary
                        continue
                    model = self._parse_event(relative, payload)
                    payloads.append((relative, payload))
                    if isinstance(model, AdapterAttemptReservation):
                        adapters.append(model)
                    elif isinstance(model, AdapterOutcomeRecord):
                        outcomes.append(model)
                    elif isinstance(model, EgressReservation):
                        egresses.append(model)
                    elif isinstance(model, EgressDispositionRecord):
                        dispositions.append(model)
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError, ValueError) as exc:
            raise ImmutableWriteError("Cannot reconcile the governed attempt ledger.") from exc

        if seen_directories != _EXPECTED_DIRECTORIES:
            raise ImmutableWriteError("Attempt ledger directory inventory is incomplete.")

        adapters.sort(key=lambda item: item.adapter_attempt_ordinal)
        outcomes.sort(key=lambda item: item.adapter_attempt_ordinal)
        egresses.sort(key=lambda item: item.actual_http_ordinal)
        dispositions.sort(key=lambda item: item.actual_http_ordinal)
        self._validate_state(adapters, outcomes, egresses, dispositions)
        if summary is not None and (
            summary.run_id != self._run_id or summary.plan_sha256 != self._plan_sha256
        ):
            raise ImmutableWriteError("Attempt summary has foreign run or plan lineage.")
        state = _LedgerState(
            adapters=tuple(adapters),
            outcomes=tuple(outcomes),
            egresses=tuple(egresses),
            dispositions=tuple(dispositions),
            event_payloads=tuple(payloads),
            summary=summary,
        )
        if summary is not None:
            expected_summary = self._build_summary(state, summary.recorded_at)
            if expected_summary != summary:
                raise ImmutableWriteError(
                    "Attempt summary does not reconcile its immutable event streams."
                )
        return state

    def _validate_state(
        self,
        adapters: list[AdapterAttemptReservation],
        outcomes: list[AdapterOutcomeRecord],
        egresses: list[EgressReservation],
        dispositions: list[EgressDispositionRecord],
    ) -> None:
        if [item.adapter_attempt_ordinal for item in adapters] != list(range(1, len(adapters) + 1)):
            raise ImmutableWriteError("Adapter attempt ordinals are not contiguous.")
        logical_sequence = [item.logical_request_ordinal for item in adapters]
        if logical_sequence and (
            logical_sequence[0] != 1
            or any(
                current not in {previous, previous + 1}
                for previous, current in pairwise(logical_sequence)
            )
        ):
            raise ImmutableWriteError("Adapter logical requests are out of governed order.")
        adapter_by_id: dict[str, AdapterAttemptReservation] = {}
        per_symbol: dict[str, int] = {}
        for reservation in adapters:
            expected_logical = CORE_UNIVERSE_SYMBOLS.index(reservation.symbol) + 1
            per_symbol[reservation.symbol] = per_symbol.get(reservation.symbol, 0) + 1
            if (
                reservation.logical_request_ordinal != expected_logical
                or reservation.symbol_attempt_ordinal != per_symbol[reservation.symbol]
                or reservation.endpoint_identity != endpoint_identity_for(reservation.symbol)
                or reservation.reservation_id
                != self._adapter_reservation_id(
                    symbol=reservation.symbol,
                    logical_request_ordinal=reservation.logical_request_ordinal,
                    symbol_attempt_ordinal=reservation.symbol_attempt_ordinal,
                    adapter_attempt_ordinal=reservation.adapter_attempt_ordinal,
                )
                or reservation.reservation_id in adapter_by_id
            ):
                raise ImmutableWriteError("Adapter reservation identity or ordering is invalid.")
            adapter_by_id[reservation.reservation_id] = reservation

        outcome_by_adapter: dict[str, AdapterOutcomeRecord] = {}
        for outcome in outcomes:
            adapter = adapter_by_id.get(outcome.reservation_id)
            if (
                adapter is None
                or outcome.adapter_attempt_ordinal != adapter.adapter_attempt_ordinal
                or outcome.reservation_id in outcome_by_adapter
                or outcome.recorded_at < adapter.reserved_at
            ):
                raise ImmutableWriteError("Adapter outcome does not bind one reservation.")
            outcome_by_adapter[outcome.reservation_id] = outcome

        if [item.actual_http_ordinal for item in egresses] != list(range(1, len(egresses) + 1)):
            raise ImmutableWriteError("HTTP egress ordinals are not contiguous.")
        egress_by_id: dict[str, EgressReservation] = {}
        egress_by_adapter: dict[str, EgressReservation] = {}
        for egress_reservation in egresses:
            adapter = adapter_by_id.get(egress_reservation.adapter_reservation_id)
            if (
                adapter is None
                or egress_reservation.symbol != adapter.symbol
                or egress_reservation.endpoint_identity != adapter.endpoint_identity
                or egress_reservation.safe_url != adapter.endpoint_identity
                or egress_reservation.reservation_id
                != self._egress_reservation_id(adapter, egress_reservation.actual_http_ordinal)
                or egress_reservation.reservation_id in egress_by_id
                or egress_reservation.adapter_reservation_id in egress_by_adapter
                or egress_reservation.reserved_at < adapter.reserved_at
            ):
                raise ImmutableWriteError("HTTP egress reservation lineage is invalid.")
            egress_by_id[egress_reservation.reservation_id] = egress_reservation
            egress_by_adapter[egress_reservation.adapter_reservation_id] = egress_reservation

        disposition_by_egress: dict[str, EgressDispositionRecord] = {}
        for disposition in dispositions:
            egress = egress_by_id.get(disposition.reservation_id)
            if (
                egress is None
                or disposition.actual_http_ordinal != egress.actual_http_ordinal
                or disposition.reservation_id in disposition_by_egress
                or disposition.recorded_at < egress.reserved_at
            ):
                raise ImmutableWriteError("HTTP egress disposition lineage is invalid.")
            disposition_by_egress[disposition.reservation_id] = disposition

        for index, adapter in enumerate(adapters):
            next_outcome = outcome_by_adapter.get(adapter.reservation_id)
            following = adapters[index + 1] if index + 1 < len(adapters) else None
            if next_outcome is None:
                if following is not None:
                    raise ImmutableWriteError(
                        "An unterminated adapter attempt precedes another logical attempt."
                    )
                continue
            if following is not None and following.reserved_at < next_outcome.recorded_at:
                raise ImmutableWriteError(
                    "An adapter attempt begins before its predecessor terminates."
                )
            if next_outcome.outcome is AdapterOutcome.SUCCEEDED:
                if following is not None and (
                    following.logical_request_ordinal != adapter.logical_request_ordinal + 1
                ):
                    raise ImmutableWriteError(
                        "A successful adapter attempt has an invalid logical successor."
                    )
            elif next_outcome.outcome in {
                AdapterOutcome.RETRYABLE_FAILURE,
                AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
            }:
                if following is not None and (
                    following.logical_request_ordinal != adapter.logical_request_ordinal
                ):
                    raise ImmutableWriteError(
                        "A retryable adapter attempt has an invalid logical successor."
                    )
            elif following is not None:
                raise ImmutableWriteError(
                    "A terminal adapter failure precedes another logical attempt."
                )

        for adapter in adapters:
            bound_outcome = outcome_by_adapter.get(adapter.reservation_id)
            egress = egress_by_adapter.get(adapter.reservation_id)
            bound_disposition = (
                None if egress is None else disposition_by_egress.get(egress.reservation_id)
            )
            if bound_outcome is None:
                continue
            if (
                bound_outcome.outcome is AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE
                and egress is not None
            ):
                raise ImmutableWriteError("Local pre-egress outcome has HTTP egress evidence.")
            if bound_outcome.outcome is AdapterOutcome.SUCCEEDED and (
                bound_disposition is None
                or bound_disposition.disposition is EgressDisposition.CONTACT_POSSIBLE
            ):
                raise ImmutableWriteError(
                    "Successful adapter outcome lacks a proven egress disposition."
                )
            if egress is not None and bound_disposition is None:
                raise ImmutableWriteError("Adapter outcome precedes its egress disposition.")
            if (
                bound_disposition is not None
                and bound_outcome.recorded_at < bound_disposition.recorded_at
            ):
                raise ImmutableWriteError("Adapter outcome chronology is invalid.")

    def _adapter_reservation_id(
        self,
        *,
        symbol: str,
        logical_request_ordinal: int,
        symbol_attempt_ordinal: int,
        adapter_attempt_ordinal: int,
    ) -> str:
        return _stable_id(
            "adapter-attempt",
            {
                "run_id": self._run_id,
                "plan_sha256": self._plan_sha256,
                "symbol": symbol,
                "logical_request_ordinal": logical_request_ordinal,
                "symbol_attempt_ordinal": symbol_attempt_ordinal,
                "adapter_attempt_ordinal": adapter_attempt_ordinal,
            },
        )

    def _egress_reservation_id(
        self,
        adapter: AdapterAttemptReservation,
        actual_http_ordinal: int,
    ) -> str:
        return _stable_id(
            "http-egress",
            {
                "run_id": self._run_id,
                "plan_sha256": self._plan_sha256,
                "adapter_reservation_id": adapter.reservation_id,
                "actual_http_ordinal": actual_http_ordinal,
            },
        )

    def _write_event(self, relative: str, model: BaseModel) -> bytes:
        payload = _canonical_json_bytes(model)
        path = self._base / Path(relative)
        try:
            safe_write_new_bytes(path, payload, self._root)
            if safe_read_bytes(path, self._root) != payload:
                raise ImmutableWriteError("Attempt-ledger event verification failed.")
        except FileExistsError as exc:
            raise ImmutableWriteError("Attempt-ledger event identity was already used.") from exc
        except ImmutableWriteError:
            raise
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot persist the attempt-ledger event.") from exc
        return payload

    def _remember_event(self, relative: str, payload: bytes, model: BaseModel) -> None:
        """Advance the verified in-process state after one exclusive create succeeds."""
        state = self._state
        adapters = state.adapters
        outcomes = state.outcomes
        egresses = state.egresses
        dispositions = state.dispositions
        if isinstance(model, AdapterAttemptReservation):
            adapters = (*adapters, model)
        elif isinstance(model, AdapterOutcomeRecord):
            outcomes = (*outcomes, model)
        elif isinstance(model, EgressReservation):
            egresses = (*egresses, model)
        elif isinstance(model, EgressDispositionRecord):
            dispositions = (*dispositions, model)
        else:
            raise ImmutableWriteError("Attempt ledger cannot remember an unknown event type.")
        self._state = _LedgerState(
            adapters=adapters,
            outcomes=outcomes,
            egresses=egresses,
            dispositions=dispositions,
            event_payloads=(*state.event_payloads, (relative, payload)),
            summary=state.summary,
        )

    def _require_unsealed(self, state: _LedgerState) -> None:
        if state.summary is not None:
            raise ImmutableWriteError("Attempt ledger is sealed by its terminal summary.")

    def reserve_adapter(
        self,
        *,
        symbol: str,
        logical_request_ordinal: int,
        endpoint_identity: str,
        started_at: datetime,
    ) -> AdapterAttemptReservation:
        """Durably reserve one adapter attempt before the client can be called."""
        state = self._state
        self._require_unsealed(state)
        started_utc = _validate_utc(started_at)
        if type(symbol) is not str or symbol not in CORE_UNIVERSE_SYMBOLS:
            raise ImmutableWriteError("Adapter symbol is outside mrie.core19.v1.")
        expected_logical = CORE_UNIVERSE_SYMBOLS.index(symbol) + 1
        if type(logical_request_ordinal) is not int or logical_request_ordinal != expected_logical:
            raise ImmutableWriteError("Adapter logical-request ordinal is invalid.")
        if endpoint_identity != endpoint_identity_for(symbol):
            raise ImmutableWriteError("Adapter endpoint identity is invalid.")
        if len(state.adapters) != len(state.outcomes):
            raise ImmutableWriteError("Prior adapter attempt lacks terminal evidence.")
        if len(state.adapters) >= ADAPTER_ATTEMPTS_TOTAL:
            raise ImmutableWriteError("The 57-attempt adapter ceiling would be exceeded.")

        per_symbol = sum(item.symbol == symbol for item in state.adapters)
        if per_symbol >= ADAPTER_ATTEMPTS_PER_SYMBOL:
            raise ImmutableWriteError("The three-attempt per-symbol ceiling would be exceeded.")
        outcome_by_id = {item.reservation_id: item for item in state.outcomes}
        for prior_symbol in CORE_UNIVERSE_SYMBOLS[: expected_logical - 1]:
            prior = [item for item in state.adapters if item.symbol == prior_symbol]
            if (
                not prior
                or outcome_by_id[prior[-1].reservation_id].outcome is not AdapterOutcome.SUCCEEDED
            ):
                raise ImmutableWriteError("Adapter logical requests are out of governed order.")
        same_symbol = [item for item in state.adapters if item.symbol == symbol]
        if same_symbol:
            prior_outcome = outcome_by_id[same_symbol[-1].reservation_id].outcome
            if prior_outcome not in {
                AdapterOutcome.RETRYABLE_FAILURE,
                AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
            }:
                raise ImmutableWriteError("Adapter attempt cannot replay a terminal symbol.")
        later_symbols = CORE_UNIVERSE_SYMBOLS[expected_logical:]
        if any(item.symbol in later_symbols for item in state.adapters):
            raise ImmutableWriteError("Adapter attempt would replay an earlier logical request.")

        adapter_ordinal = len(state.adapters) + 1
        symbol_ordinal = per_symbol + 1
        reservation = AdapterAttemptReservation(
            reservation_id=self._adapter_reservation_id(
                symbol=symbol,
                logical_request_ordinal=logical_request_ordinal,
                symbol_attempt_ordinal=symbol_ordinal,
                adapter_attempt_ordinal=adapter_ordinal,
            ),
            run_id=self._run_id,
            plan_sha256=self._plan_sha256,
            symbol=symbol,
            logical_request_ordinal=logical_request_ordinal,
            symbol_attempt_ordinal=symbol_ordinal,
            adapter_attempt_ordinal=adapter_ordinal,
            endpoint_identity=endpoint_identity,
            reserved_at=started_utc,
        )
        relative = f"adapter/reservations/{adapter_ordinal:06d}.json"
        payload = self._write_event(relative, reservation)
        self._remember_event(relative, payload, reservation)
        return reservation

    def reserve_egress(
        self,
        adapter_reservation: AdapterAttemptReservation,
        safe_url: str,
        reserved_at: datetime,
    ) -> EgressReservation:
        """Durably reserve the actual-HTTP ordinal immediately before transport."""
        state = self._state
        self._require_unsealed(state)
        reserved_utc = _validate_utc(reserved_at)
        if not isinstance(adapter_reservation, AdapterAttemptReservation):
            raise ImmutableWriteError("HTTP egress lacks an adapter reservation.")
        stored = next(
            (
                item
                for item in state.adapters
                if item.reservation_id == adapter_reservation.reservation_id
            ),
            None,
        )
        if stored != adapter_reservation:
            raise ImmutableWriteError("HTTP egress adapter reservation is foreign or changed.")
        if any(item.reservation_id == stored.reservation_id for item in state.outcomes):
            raise ImmutableWriteError("HTTP egress cannot follow an adapter outcome.")
        if any(item.adapter_reservation_id == stored.reservation_id for item in state.egresses):
            raise ImmutableWriteError("Only one HTTP egress is permitted per adapter attempt.")
        if type(safe_url) is not str or safe_url != stored.endpoint_identity:
            raise ImmutableWriteError("HTTP egress URL is outside the frozen endpoint identity.")
        if reserved_utc < stored.reserved_at:
            raise ImmutableWriteError("HTTP egress reservation chronology is invalid.")
        if len(state.egresses) >= HTTP_EGRESSES_TOTAL:
            raise ImmutableWriteError("The 57-contact HTTP ceiling would be exceeded.")
        ordinal = len(state.egresses) + 1
        reservation = EgressReservation(
            reservation_id=self._egress_reservation_id(stored, ordinal),
            run_id=self._run_id,
            plan_sha256=self._plan_sha256,
            adapter_reservation_id=stored.reservation_id,
            symbol=stored.symbol,
            endpoint_identity=stored.endpoint_identity,
            actual_http_ordinal=ordinal,
            safe_url=safe_url,
            reserved_at=reserved_utc,
        )
        relative = f"egress/reservations/{ordinal:06d}.json"
        payload = self._write_event(relative, reservation)
        self._remember_event(relative, payload, reservation)
        return reservation

    def record_egress_disposition(
        self,
        reservation: EgressReservation,
        disposition: EgressDisposition,
        *,
        recorded_at: datetime,
    ) -> EgressDispositionRecord:
        """Publish exactly one terminal disposition for a reserved egress."""
        state = self._state
        self._require_unsealed(state)
        recorded_utc = _validate_utc(recorded_at)
        if not isinstance(disposition, EgressDisposition):
            raise ImmutableWriteError("HTTP egress disposition is invalid.")
        stored = next(
            (item for item in state.egresses if item.reservation_id == reservation.reservation_id),
            None,
        )
        if stored != reservation:
            raise ImmutableWriteError("HTTP egress reservation is foreign or changed.")
        if any(item.reservation_id == stored.reservation_id for item in state.dispositions):
            raise ImmutableWriteError("HTTP egress disposition is already recorded.")
        if recorded_utc < stored.reserved_at:
            raise ImmutableWriteError("HTTP egress disposition chronology is invalid.")
        record = EgressDispositionRecord(
            reservation_id=stored.reservation_id,
            run_id=self._run_id,
            plan_sha256=self._plan_sha256,
            actual_http_ordinal=stored.actual_http_ordinal,
            disposition=disposition,
            recorded_at=recorded_utc,
        )
        relative = f"egress/dispositions/{stored.actual_http_ordinal:06d}.json"
        payload = self._write_event(relative, record)
        self._remember_event(relative, payload, record)
        return record

    def has_egress_reservation(self, reservation: AdapterAttemptReservation) -> bool:
        """Report whether the adapter reached the durably reserved egress hook."""
        state = self._state
        stored = next(
            (item for item in state.adapters if item.reservation_id == reservation.reservation_id),
            None,
        )
        if stored != reservation:
            raise ImmutableWriteError("Adapter reservation is foreign or changed.")
        return any(item.adapter_reservation_id == stored.reservation_id for item in state.egresses)

    def egress_disposition_for(
        self,
        reservation: AdapterAttemptReservation,
    ) -> EgressDisposition | None:
        """Return the proven disposition for one attempt, or ``None`` if unresolved."""
        state = self._state
        stored = next(
            (item for item in state.adapters if item.reservation_id == reservation.reservation_id),
            None,
        )
        if stored != reservation:
            raise ImmutableWriteError("Adapter reservation is foreign or changed.")
        egress = next(
            (
                item
                for item in state.egresses
                if item.adapter_reservation_id == stored.reservation_id
            ),
            None,
        )
        if egress is None:
            return None
        disposition = next(
            (item for item in state.dispositions if item.reservation_id == egress.reservation_id),
            None,
        )
        return None if disposition is None else disposition.disposition

    def adapter_attempt_count_for(self, symbol: str) -> int:
        """Return the durable per-symbol count, including a prior resumable attempt."""
        if type(symbol) is not str or symbol not in CORE_UNIVERSE_SYMBOLS:
            raise ImmutableWriteError("Adapter symbol is outside mrie.core19.v1.")
        self._state = self._load_state()
        return sum(item.symbol == symbol for item in self._state.adapters)

    def verified_adapter_reservations(self) -> tuple[AdapterAttemptReservation, ...]:
        """Return the exact durable reservations without requiring a terminal summary."""
        self._state = self._load_state()
        return self._state.adapters

    def record_adapter_outcome(
        self,
        reservation: AdapterAttemptReservation,
        outcome: AdapterOutcome,
        *,
        recorded_at: datetime,
        detail_code: str | None = None,
    ) -> AdapterOutcomeRecord:
        """Publish exactly one terminal outcome for a reserved adapter attempt."""
        state = self._state
        self._require_unsealed(state)
        recorded_utc = _validate_utc(recorded_at)
        if not isinstance(outcome, AdapterOutcome):
            raise ImmutableWriteError("Adapter outcome is invalid.")
        stored = next(
            (item for item in state.adapters if item.reservation_id == reservation.reservation_id),
            None,
        )
        if stored != reservation:
            raise ImmutableWriteError("Adapter reservation is foreign or changed.")
        if any(item.reservation_id == stored.reservation_id for item in state.outcomes):
            raise ImmutableWriteError("Adapter outcome is already recorded.")
        if recorded_utc < stored.reserved_at:
            raise ImmutableWriteError("Adapter outcome chronology is invalid.")
        has_egress = any(
            item.adapter_reservation_id == stored.reservation_id for item in state.egresses
        )
        egress = next(
            (
                item
                for item in state.egresses
                if item.adapter_reservation_id == stored.reservation_id
            ),
            None,
        )
        if outcome is AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE and has_egress:
            raise ImmutableWriteError("Local pre-egress outcome cannot have egress evidence.")
        if outcome is AdapterOutcome.SUCCEEDED and not has_egress:
            raise ImmutableWriteError("Successful adapter attempt lacks egress evidence.")
        disposition = next(
            (
                item
                for item in state.dispositions
                if egress is not None and item.reservation_id == egress.reservation_id
            ),
            None,
        )
        if disposition is not None and recorded_utc < disposition.recorded_at:
            raise ImmutableWriteError("Adapter outcome chronology is invalid.")
        if egress is not None and disposition is None:
            if outcome is AdapterOutcome.SUCCEEDED:
                raise ImmutableWriteError(
                    "Successful adapter attempt cannot precede its egress disposition."
                )
            self.record_egress_disposition(
                egress,
                EgressDisposition.CONTACT_POSSIBLE,
                recorded_at=recorded_utc,
            )
        elif outcome is AdapterOutcome.SUCCEEDED and (
            disposition is None or disposition.disposition is EgressDisposition.CONTACT_POSSIBLE
        ):
            raise ImmutableWriteError(
                "Successful adapter attempt requires a proven egress disposition."
            )
        record = AdapterOutcomeRecord(
            reservation_id=stored.reservation_id,
            run_id=self._run_id,
            plan_sha256=self._plan_sha256,
            adapter_attempt_ordinal=stored.adapter_attempt_ordinal,
            outcome=outcome,
            detail_code=detail_code,
            recorded_at=recorded_utc,
        )
        relative = f"adapter/outcomes/{stored.adapter_attempt_ordinal:06d}.json"
        payload = self._write_event(relative, record)
        self._remember_event(relative, payload, record)
        return record

    def _record_missing_dispositions(self, recorded_at: datetime) -> None:
        state = self._state
        disposition_ids = {item.reservation_id for item in state.dispositions}
        for reservation in state.egresses:
            if reservation.reservation_id not in disposition_ids:
                self.record_egress_disposition(
                    reservation,
                    EgressDisposition.CONTACT_POSSIBLE,
                    recorded_at=recorded_at,
                )

    def _build_summary(self, state: _LedgerState, recorded_at: datetime) -> AttemptLedgerSummary:
        adapter_payloads = tuple(
            item for item in state.event_payloads if item[0].startswith("adapter/")
        )
        egress_payloads = tuple(
            item for item in state.event_payloads if item[0].startswith("egress/")
        )
        adapter_event_count, adapter_bytes, adapter_digest = _aggregate(adapter_payloads)
        egress_event_count, egress_bytes, egress_digest = _aggregate(egress_payloads)
        dispositions = [item.disposition for item in state.dispositions]
        outcome_by_id = {item.reservation_id: item for item in state.outcomes}
        logical_requests = {item.logical_request_ordinal for item in state.adapters}
        symbol_counts = tuple(
            SymbolAdapterCount(
                symbol=symbol,
                logical_request_ordinal=index,
                adapter_attempt_count=sum(item.symbol == symbol for item in state.adapters),
            )
            for index, symbol in enumerate(CORE_UNIVERSE_SYMBOLS, start=1)
        )
        every_symbol_succeeded = all(
            any(
                item.symbol == symbol
                and outcome_by_id.get(item.reservation_id) is not None
                and outcome_by_id[item.reservation_id].outcome is AdapterOutcome.SUCCEEDED
                for item in state.adapters
            )
            for symbol in CORE_UNIVERSE_SYMBOLS
        )
        complete = (
            len(logical_requests) == len(CORE_UNIVERSE_SYMBOLS)
            and len(state.adapters) == len(state.outcomes)
            and len(state.egresses) == len(state.dispositions)
            and EgressDisposition.CONTACT_POSSIBLE not in dispositions
            and every_symbol_succeeded
        )
        recorded_utc = _validate_utc(recorded_at)
        event_times = (
            *(item.reserved_at for item in state.adapters),
            *(item.recorded_at for item in state.outcomes),
            *(item.reserved_at for item in state.egresses),
            *(item.recorded_at for item in state.dispositions),
        )
        if event_times and recorded_utc < max(event_times):
            raise ImmutableWriteError("Attempt summary chronology is invalid.")
        summary_fields: dict[str, object] = {
            "schema_version": ATTEMPT_SUMMARY_SCHEMA_VERSION,
            "run_id": self._run_id,
            "plan_sha256": self._plan_sha256,
            "adapter_event_count": adapter_event_count,
            "adapter_event_byte_count": adapter_bytes,
            "adapter_event_aggregate_sha256": adapter_digest,
            "adapter_reservation_count": len(state.adapters),
            "adapter_outcome_count": len(state.outcomes),
            "egress_event_count": egress_event_count,
            "egress_event_byte_count": egress_bytes,
            "egress_event_aggregate_sha256": egress_digest,
            "egress_reservation_count": len(state.egresses),
            "egress_disposition_count": len(state.dispositions),
            "logical_request_count": len(logical_requests),
            "per_symbol_adapter_counts": symbol_counts,
            "contacted_count": dispositions.count(EgressDisposition.CONTACTED),
            "no_contact_count": dispositions.count(EgressDisposition.NO_CONTACT),
            "contact_possible_count": dispositions.count(EgressDisposition.CONTACT_POSSIBLE),
            "authority_consumed": any(
                item in {EgressDisposition.CONTACTED, EgressDisposition.CONTACT_POSSIBLE}
                for item in dispositions
            ),
            "complete": complete,
            "recorded_at": recorded_utc,
        }
        identity_fields = {
            **summary_fields,
            "per_symbol_adapter_counts": [item.model_dump(mode="json") for item in symbol_counts],
            "recorded_at": recorded_utc.isoformat().replace("+00:00", "Z"),
        }
        summary_id = _stable_id("attempt-summary", identity_fields)
        return AttemptLedgerSummary.model_validate(
            {"summary_id": summary_id, **summary_fields}, strict=True
        )

    @staticmethod
    def _latest_event_time(state: _LedgerState) -> datetime:
        event_times = (
            *(item.reserved_at for item in state.adapters),
            *(item.recorded_at for item in state.outcomes),
            *(item.reserved_at for item in state.egresses),
            *(item.recorded_at for item in state.dispositions),
        )
        return max(event_times, default=datetime(1970, 1, 1, tzinfo=UTC))

    def recovery_state(self) -> AttemptLedgerRecoveryState:
        """Classify restart safety without writing, sealing, or inferring contact."""
        self._state = self._load_state()
        state = self._state

        def result(kind: AttemptLedgerRecoveryKind) -> AttemptLedgerRecoveryState:
            return AttemptLedgerRecoveryState(
                kind=kind,
                adapter_reservation_count=len(state.adapters),
                adapter_outcome_count=len(state.outcomes),
                egress_reservation_count=len(state.egresses),
                egress_disposition_count=len(state.dispositions),
            )

        if state.summary is not None:
            return result(
                AttemptLedgerRecoveryKind.SEALED_COMPLETE
                if state.summary.complete
                else AttemptLedgerRecoveryKind.SEALED_INCOMPLETE
            )
        if not state.adapters:
            return result(AttemptLedgerRecoveryKind.EMPTY)
        provisional = self._build_summary(state, self._latest_event_time(state))
        if provisional.complete:
            return result(AttemptLedgerRecoveryKind.UNSEALED_COMPLETE)

        disposition_by_id = {item.reservation_id: item for item in state.dispositions}
        egress_by_adapter = {item.adapter_reservation_id: item for item in state.egresses}
        dispositions: list[EgressDisposition] = []
        unresolved_egress = False
        for egress in state.egresses:
            disposition = disposition_by_id.get(egress.reservation_id)
            if disposition is None:
                unresolved_egress = True
            else:
                dispositions.append(disposition.disposition)
        if unresolved_egress or any(
            item in {EgressDisposition.CONTACTED, EgressDisposition.CONTACT_POSSIBLE}
            for item in dispositions
        ):
            return result(AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN)

        outcome_by_id = {item.reservation_id: item for item in state.outcomes}
        if any(
            outcome.outcome
            not in {
                AdapterOutcome.RETRYABLE_FAILURE,
                AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
            }
            for outcome in state.outcomes
        ):
            return result(AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT)
        pending = tuple(
            adapter for adapter in state.adapters if adapter.reservation_id not in outcome_by_id
        )
        if len(pending) > 1:
            return result(AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN)
        if pending:
            pending_egress = egress_by_adapter.get(pending[0].reservation_id)
            if pending_egress is not None:
                disposition = disposition_by_id.get(pending_egress.reservation_id)
                if (
                    disposition is None
                    or disposition.disposition is not EgressDisposition.NO_CONTACT
                ):
                    return result(AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN)
        current_symbol = state.adapters[-1].symbol
        symbol_count = sum(item.symbol == current_symbol for item in state.adapters)
        if (
            len(state.adapters) < ADAPTER_ATTEMPTS_TOTAL
            and symbol_count < ADAPTER_ATTEMPTS_PER_SYMBOL
        ):
            return result(AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT)
        return result(AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT)

    def reconcile_proven_no_contact_interruption(
        self,
        *,
        recorded_at: datetime,
    ) -> AttemptLedgerRecoveryState:
        """Close at most one crashed attempt only when no contact is independently proven."""
        state = self.recovery_state()
        if state.kind not in {
            AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT,
            AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT,
        }:
            return state
        current = self._state
        if len(current.adapters) == len(current.outcomes):
            return state
        if len(current.adapters) != len(current.outcomes) + 1:
            raise ImmutableWriteError("Attempt ledger interruption evidence is ambiguous.")
        pending = current.adapters[-1]
        egress = next(
            (
                item
                for item in current.egresses
                if item.adapter_reservation_id == pending.reservation_id
            ),
            None,
        )
        if egress is None:
            outcome = AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE
            detail_code = "RECOVERED_LOCAL_PRE_EGRESS_INTERRUPTION"
        else:
            disposition = next(
                (
                    item
                    for item in current.dispositions
                    if item.reservation_id == egress.reservation_id
                ),
                None,
            )
            if disposition is None or disposition.disposition is not EgressDisposition.NO_CONTACT:
                raise ImmutableWriteError(
                    "Attempt ledger interruption cannot be resumed without contact."
                )
            outcome = AdapterOutcome.RETRYABLE_FAILURE
            detail_code = "RECOVERED_VERIFIED_NO_CONTACT_INTERRUPTION"
        self.record_adapter_outcome(
            pending,
            outcome,
            detail_code=detail_code,
            recorded_at=recorded_at,
        )
        return self.recovery_state()

    def summarize(
        self,
        *,
        require_complete: bool,
        recorded_at: datetime,
    ) -> PublishedAttemptLedgerSummary:
        """Reconcile, conservatively close unknown egress, and seal the ledger."""
        if type(require_complete) is not bool:
            raise ImmutableWriteError("Attempt summary completeness mode is invalid.")
        self._state = self._load_state()
        state = self._state
        if state.summary is not None:
            if require_complete and not state.summary.complete:
                raise ImmutableWriteError(
                    "Attempt ledger is incomplete and cannot satisfy COMPLETE."
                )
            payload = safe_read_bytes(self._base / "summary.json", self._root)
            return PublishedAttemptLedgerSummary(
                summary=state.summary,
                path=self._base / "summary.json",
                content_sha256=hashlib.sha256(payload).hexdigest().upper(),
                byte_count=len(payload),
            )
        recorded_utc = _validate_utc(recorded_at)
        existing_event_times = (
            *(item.reserved_at for item in state.adapters),
            *(item.recorded_at for item in state.outcomes),
            *(item.reserved_at for item in state.egresses),
            *(item.recorded_at for item in state.dispositions),
        )
        if existing_event_times and recorded_utc < max(existing_event_times):
            raise ImmutableWriteError("Attempt summary chronology is invalid.")
        self._record_missing_dispositions(recorded_utc)
        state = self._state
        summary = self._build_summary(state, recorded_utc)
        if require_complete and not summary.complete:
            raise ImmutableWriteError("Attempt ledger is incomplete and cannot publish COMPLETE.")
        payload = _canonical_json_bytes(summary)
        path = self._base / "summary.json"
        try:
            safe_write_new_bytes(path, payload, self._root)
            verified = safe_read_bytes(path, self._root)
        except FileExistsError as exc:
            raise ImmutableWriteError("Attempt summary was already published.") from exc
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise ImmutableWriteError("Cannot publish the attempt summary.") from exc
        if verified != payload:
            raise ImmutableWriteError("Attempt summary verification failed.")
        self._state = _LedgerState(
            adapters=state.adapters,
            outcomes=state.outcomes,
            egresses=state.egresses,
            dispositions=state.dispositions,
            event_payloads=state.event_payloads,
            summary=summary,
        )
        return PublishedAttemptLedgerSummary(
            summary=summary,
            path=path,
            content_sha256=hashlib.sha256(payload).hexdigest().upper(),
            byte_count=len(payload),
        )

    def verify_summary(
        self,
        published: PublishedAttemptLedgerSummary,
        *,
        require_complete: bool = True,
    ) -> PublishedAttemptLedgerSummary:
        """Re-read and reconcile a published summary against both event streams."""
        if not isinstance(published, PublishedAttemptLedgerSummary):
            raise ImmutableWriteError("Attempt summary publication identity is invalid.")
        if type(require_complete) is not bool:
            raise ImmutableWriteError("Attempt summary completeness mode is invalid.")
        state = self._load_state()
        if state.summary is None:
            raise ImmutableWriteError("Attempt summary has not been published.")
        if require_complete and not state.summary.complete:
            raise ImmutableWriteError("Attempt summary is incomplete.")
        path = self._base / "summary.json"
        payload = safe_read_bytes(path, self._root)
        verified = PublishedAttemptLedgerSummary(
            summary=state.summary,
            path=path,
            content_sha256=hashlib.sha256(payload).hexdigest().upper(),
            byte_count=len(payload),
        )
        if verified != published:
            raise ImmutableWriteError("Attempt summary publication identity changed.")
        self._state = state
        return verified

    def verified_adapter_attempts(
        self,
        *,
        require_complete: bool = True,
    ) -> tuple[VerifiedAdapterAttempt, ...]:
        """Return exact terminal attempt records reloaded from immutable evidence."""
        if type(require_complete) is not bool:
            raise ImmutableWriteError("Attempt completeness mode is invalid.")
        state = self._load_state()
        if state.summary is None:
            raise ImmutableWriteError("Attempt summary has not been published.")
        if require_complete and not state.summary.complete:
            raise ImmutableWriteError("Attempt summary is incomplete.")
        outcome_by_id = {item.reservation_id: item for item in state.outcomes}
        egress_by_adapter = {item.adapter_reservation_id: item for item in state.egresses}
        disposition_by_id = {item.reservation_id: item for item in state.dispositions}
        attempts: list[VerifiedAdapterAttempt] = []
        for reservation in state.adapters:
            outcome = outcome_by_id.get(reservation.reservation_id)
            if outcome is None:
                raise ImmutableWriteError("Adapter attempt lacks terminal outcome evidence.")
            egress = egress_by_adapter.get(reservation.reservation_id)
            disposition = None if egress is None else disposition_by_id.get(egress.reservation_id)
            attempts.append(
                VerifiedAdapterAttempt(
                    reservation=reservation,
                    outcome=outcome,
                    egress_reservation=egress,
                    egress_disposition=disposition,
                )
            )
        self._state = state
        return tuple(attempts)
