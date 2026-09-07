"""Offline adversarial tests for the IR-I1 dual attempt ledger."""

from __future__ import annotations

import json
import os
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import cast

import pytest
from pydantic import BaseModel, ValidationError

from mrie.errors import ImmutableWriteError
from mrie.paths import safe_read_bytes as governed_read_bytes
from mrie.paths import safe_write_new_bytes as governed_write_new_bytes
from mrie.sources import attempt_ledger as ledger_module
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    AdapterOutcome,
    AdapterOutcomeRecord,
    AttemptLedgerRecoveryKind,
    EgressDisposition,
    ImmutableAttemptLedger,
    PublishedAttemptLedgerSummary,
    endpoint_identity_for,
)
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from tests.support import create_governed_root

STARTED = datetime(2026, 9, 7, 4, 0, tzinfo=UTC)
PLAN_SHA256 = "A" * 64


def _ledger(tmp_path: Path, *, run_id: str = "ir-i1-synthetic") -> ImmutableAttemptLedger:
    root = create_governed_root(tmp_path / "project")
    return ImmutableAttemptLedger(
        root,
        root / "data/synthetic/attempts" / run_id,
        run_id=run_id,
        plan_sha256=PLAN_SHA256,
    )


def _complete_attempt(
    ledger: ImmutableAttemptLedger,
    symbol: str,
    *,
    outcome: AdapterOutcome,
    offset: int,
) -> None:
    logical = CORE_UNIVERSE_SYMBOLS.index(symbol) + 1
    reservation = ledger.reserve_adapter(
        symbol=symbol,
        logical_request_ordinal=logical,
        endpoint_identity=endpoint_identity_for(symbol),
        started_at=STARTED + timedelta(microseconds=offset * 3),
    )
    egress = ledger.reserve_egress(
        reservation,
        endpoint_identity_for(symbol),
        STARTED + timedelta(microseconds=offset * 3 + 1),
    )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.CONTACTED,
        recorded_at=STARTED + timedelta(microseconds=offset * 3 + 2),
    )
    ledger.record_adapter_outcome(
        reservation,
        outcome,
        detail_code="SYNTHETIC_RESULT",
        recorded_at=STARTED + timedelta(microseconds=offset * 3 + 2),
    )


def _forged_state_attempt(
    ledger: ImmutableAttemptLedger,
    symbol: str,
    *,
    adapter_ordinal: int,
    symbol_attempt_ordinal: int = 1,
    outcome: AdapterOutcome = AdapterOutcome.SUCCEEDED,
) -> tuple[AdapterAttemptReservation, AdapterOutcomeRecord]:
    logical_ordinal = CORE_UNIVERSE_SYMBOLS.index(symbol) + 1
    reservation_id = ledger._adapter_reservation_id(
        symbol=symbol,
        logical_request_ordinal=logical_ordinal,
        symbol_attempt_ordinal=symbol_attempt_ordinal,
        adapter_attempt_ordinal=adapter_ordinal,
    )
    reservation = AdapterAttemptReservation(
        reservation_id=reservation_id,
        run_id=ledger.run_id,
        plan_sha256=ledger.plan_sha256,
        symbol=symbol,
        logical_request_ordinal=logical_ordinal,
        symbol_attempt_ordinal=symbol_attempt_ordinal,
        adapter_attempt_ordinal=adapter_ordinal,
        endpoint_identity=endpoint_identity_for(symbol),
        reserved_at=STARTED + timedelta(microseconds=adapter_ordinal),
    )
    outcome_record = AdapterOutcomeRecord(
        reservation_id=reservation_id,
        run_id=ledger.run_id,
        plan_sha256=ledger.plan_sha256,
        adapter_attempt_ordinal=adapter_ordinal,
        outcome=outcome,
        recorded_at=STARTED + timedelta(microseconds=adapter_ordinal),
    )
    return reservation, outcome_record


def test_dual_ledger_reconciles_exact_nineteen_successes_and_seals(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    for offset, symbol in enumerate(CORE_UNIVERSE_SYMBOLS):
        _complete_attempt(ledger, symbol, outcome=AdapterOutcome.SUCCEEDED, offset=offset)

    published = ledger.summarize(
        require_complete=True,
        recorded_at=STARTED + timedelta(minutes=1),
    )

    summary = published.summary
    assert summary.complete is True
    assert summary.logical_request_count == 19
    assert summary.adapter_reservation_count == summary.adapter_outcome_count == 19
    assert summary.egress_reservation_count == summary.egress_disposition_count == 19
    assert summary.adapter_event_count == summary.egress_event_count == 38
    assert summary.contacted_count == 19
    assert summary.no_contact_count == summary.contact_possible_count == 0
    assert summary.authority_consumed is True
    assert [item.symbol for item in summary.per_symbol_adapter_counts] == list(
        CORE_UNIVERSE_SYMBOLS
    )
    assert {item.adapter_attempt_count for item in summary.per_symbol_adapter_counts} == {1}
    assert len(published.content_sha256) == 64 and published.byte_count > 0
    assert ledger.verify_summary(published) == published
    attempts = ledger.verified_adapter_attempts()
    assert len(attempts) == 19
    assert tuple(item.reservation.symbol for item in attempts) == CORE_UNIVERSE_SYMBOLS
    assert {item.outcome.outcome for item in attempts} == {AdapterOutcome.SUCCEEDED}
    assert {
        item.egress_disposition.disposition
        for item in attempts
        if item.egress_disposition is not None
    } == {EgressDisposition.CONTACTED}
    with pytest.raises(ImmutableWriteError, match="identity changed"):
        ledger.verify_summary(replace(published, byte_count=published.byte_count + 1))

    reopened = ImmutableAttemptLedger(
        ledger.base_path.parents[3],
        ledger.base_path,
        run_id=ledger.run_id,
        plan_sha256=ledger.plan_sha256,
    )
    assert reopened.summarize(require_complete=True, recorded_at=STARTED) == published
    with pytest.raises(ImmutableWriteError, match="sealed"):
        reopened.reserve_adapter(
            symbol="UUP",
            logical_request_ordinal=19,
            endpoint_identity=endpoint_identity_for("UUP"),
            started_at=STARTED,
        )


def test_exact_fifty_seven_attempts_are_supported_without_raising_ceiling(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-max-attempts")
    offset = 0
    for symbol in CORE_UNIVERSE_SYMBOLS:
        for attempt_number in range(1, 4):
            outcome = (
                AdapterOutcome.SUCCEEDED
                if attempt_number == 3
                else AdapterOutcome.RETRYABLE_FAILURE
            )
            _complete_attempt(ledger, symbol, outcome=outcome, offset=offset)
            offset += 1

    published = ledger.summarize(require_complete=True, recorded_at=STARTED + timedelta(hours=1))
    assert published.summary.adapter_reservation_count == 57
    assert published.summary.egress_reservation_count == 57
    assert published.summary.contacted_count == 57
    assert {item.adapter_attempt_count for item in published.summary.per_symbol_adapter_counts} == {
        3
    }


def test_fourth_symbol_attempt_fails_before_an_event_can_be_created(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-fourth-blocked")
    for offset in range(3):
        _complete_attempt(
            ledger,
            "XLK",
            outcome=AdapterOutcome.RETRYABLE_FAILURE,
            offset=offset,
        )

    with pytest.raises(ImmutableWriteError, match="three-attempt"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED + timedelta(minutes=1),
        )
    assert len(list((ledger.base_path / "adapter/reservations").glob("*.json"))) == 3


def test_fifty_eighth_attempt_fails_before_an_event_can_be_created(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-58th-blocked")
    offset = 0
    for symbol in CORE_UNIVERSE_SYMBOLS:
        for attempt_number in range(1, 4):
            _complete_attempt(
                ledger,
                symbol,
                outcome=(
                    AdapterOutcome.SUCCEEDED
                    if attempt_number == 3
                    else AdapterOutcome.RETRYABLE_FAILURE
                ),
                offset=offset,
            )
            offset += 1

    with pytest.raises(ImmutableWriteError, match="57-attempt"):
        ledger.reserve_adapter(
            symbol="UUP",
            logical_request_ordinal=19,
            endpoint_identity=endpoint_identity_for("UUP"),
            started_at=STARTED + timedelta(hours=1),
        )
    assert len(list((ledger.base_path / "adapter/reservations").glob("*.json"))) == 57


def test_reservation_persistence_failure_occurs_before_caller_can_contact(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-persistence-failure")

    def fail_write(_path: Path, _payload: bytes, _root: Path) -> Path:
        raise OSError("synthetic durable-write failure")

    monkeypatch.setattr(ledger_module, "safe_write_new_bytes", fail_write)
    with pytest.raises(ImmutableWriteError, match="persist"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )
    assert not list((ledger.base_path / "adapter/reservations").glob("*.json"))


def test_read_existing_mode_refuses_missing_directories_without_creating_them(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    base = root / "data/synthetic/attempts/missing-inventory"
    base.mkdir(parents=True)

    with pytest.raises(ImmutableWriteError, match="directory inventory is incomplete"):
        ImmutableAttemptLedger(
            root,
            base,
            run_id="ir-i1-read-existing",
            plan_sha256=PLAN_SHA256,
            create_missing_directories=False,
        )

    assert list(base.iterdir()) == []


def test_egress_persistence_failure_and_duplicate_both_fail_before_transport(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-egress-write-boundary")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    original_write = governed_write_new_bytes

    def fail_egress(path: Path, payload: bytes, root: Path) -> Path:
        if "egress" in path.parts:
            raise OSError("synthetic egress-ledger failure")
        return original_write(path, payload, root)

    monkeypatch.setattr(ledger_module, "safe_write_new_bytes", fail_egress)
    with pytest.raises(ImmutableWriteError, match="persist"):
        ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    assert not list((ledger.base_path / "egress/reservations").glob("*.json"))

    monkeypatch.setattr(ledger_module, "safe_write_new_bytes", original_write)
    ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    with pytest.raises(ImmutableWriteError, match="Only one HTTP egress"):
        ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    assert len(list((ledger.base_path / "egress/reservations").glob("*.json"))) == 1


def test_tamper_and_out_of_order_replay_are_rejected(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-tamper")
    reservation = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    with pytest.raises(ImmutableWriteError, match="terminal evidence"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )
    ledger.record_adapter_outcome(
        reservation,
        AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
        detail_code="LOCAL_VALIDATION_FAILURE",
        recorded_at=STARTED,
    )
    with pytest.raises(ImmutableWriteError, match="order"):
        ledger.reserve_adapter(
            symbol="XLF",
            logical_request_ordinal=2,
            endpoint_identity=endpoint_identity_for("XLF"),
            started_at=STARTED,
        )

    event = ledger.base_path / "adapter/reservations/000001.json"
    event.write_bytes(event.read_bytes() + b"\n")
    with pytest.raises(ImmutableWriteError, match="canonical JSON"):
        ImmutableAttemptLedger(
            ledger.base_path.parents[3],
            ledger.base_path,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
        )
    assert reservation.adapter_attempt_ordinal == 1


def test_reload_state_rejects_canonical_forged_global_symbol_order(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-forged-global-order")
    xlf, xlf_outcome = _forged_state_attempt(ledger, "XLF", adapter_ordinal=1)
    xlk, xlk_outcome = _forged_state_attempt(ledger, "XLK", adapter_ordinal=2)
    with pytest.raises(ImmutableWriteError, match="logical requests"):
        ledger._validate_state([xlf, xlk], [xlf_outcome, xlk_outcome], [], [])


@pytest.mark.parametrize(
    ("first_outcome", "second_symbol", "second_symbol_attempt", "message"),
    (
        (AdapterOutcome.RETRYABLE_FAILURE, "XLF", 1, "retryable"),
        (AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE, "XLF", 1, "retryable"),
        (AdapterOutcome.TERMINAL_FAILURE, "XLF", 1, "terminal"),
        (AdapterOutcome.SUCCEEDED, "XLK", 2, "successful"),
    ),
)
def test_reload_state_rejects_forged_attempt_state_transitions(
    tmp_path: Path,
    first_outcome: AdapterOutcome,
    second_symbol: str,
    second_symbol_attempt: int,
    message: str,
) -> None:
    ledger = _ledger(tmp_path, run_id=f"ir-i1-forged-{first_outcome.value.casefold()}")
    first, first_record = _forged_state_attempt(
        ledger,
        "XLK",
        adapter_ordinal=1,
        outcome=first_outcome,
    )
    second, second_record = _forged_state_attempt(
        ledger,
        second_symbol,
        adapter_ordinal=2,
        symbol_attempt_ordinal=second_symbol_attempt,
    )
    with pytest.raises(ImmutableWriteError, match=message):
        ledger._validate_state([first, second], [first_record, second_record], [], [])


def test_reload_state_rejects_next_attempt_before_predecessor_outcome(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-forged-cross-attempt-time")
    first, first_record = _forged_state_attempt(
        ledger,
        "XLK",
        adapter_ordinal=1,
        outcome=AdapterOutcome.SUCCEEDED,
    )
    second, second_record = _forged_state_attempt(
        ledger,
        "XLF",
        adapter_ordinal=2,
        outcome=AdapterOutcome.SUCCEEDED,
    )
    second = second.model_copy(update={"reserved_at": STARTED})

    with pytest.raises(ImmutableWriteError, match="predecessor terminates"):
        ledger._validate_state([first, second], [first_record, second_record], [], [])


def test_unknown_egress_is_closed_contact_possible_and_incomplete(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-ambiguous-egress")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)

    published = ledger.summarize(require_complete=False, recorded_at=STARTED)

    assert published.summary.complete is False
    assert published.summary.contact_possible_count == 1
    assert published.summary.authority_consumed is True
    assert published.summary.adapter_outcome_count == 0
    assert published.summary.egress_disposition_count == 1
    with pytest.raises(ImmutableWriteError, match="cannot satisfy COMPLETE"):
        ledger.summarize(require_complete=True, recorded_at=STARTED)


def test_local_pre_egress_failure_does_not_consume_authority(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-local-failure")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
        detail_code="LOCAL_VALIDATION_FAILURE",
        recorded_at=STARTED,
    )

    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.authority_consumed is False
    assert published.summary.egress_reservation_count == 0
    assert published.summary.adapter_reservation_count == 1


def test_proven_no_contact_disposition_does_not_consume_authority(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-proven-no-contact")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED,
    )
    ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.TERMINAL_FAILURE,
        recorded_at=STARTED,
    )

    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.no_contact_count == 1
    assert published.summary.contacted_count == published.summary.contact_possible_count == 0
    assert published.summary.authority_consumed is False


def test_crash_before_egress_is_reconciled_and_preserves_remaining_retry_budget(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-recover-before-egress")
    first = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )

    state = ledger.recovery_state()
    assert state.kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    assert state.adapter_reservation_count == 1
    assert state.adapter_outcome_count == 0

    recovered = ledger.reconcile_proven_no_contact_interruption(
        recorded_at=STARTED + timedelta(microseconds=1)
    )

    assert recovered.kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    assert ledger.adapter_attempt_count_for("XLK") == 1
    attempts = ledger.verified_adapter_reservations()
    assert attempts == (first,)
    second = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED + timedelta(microseconds=2),
    )
    assert second.symbol_attempt_ordinal == 2
    assert second.adapter_attempt_ordinal == 2


def test_crash_after_proven_no_contact_is_reconciled_as_retryable(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-recover-proven-no-contact")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(
        adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=1),
    )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED + timedelta(microseconds=2),
    )

    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    recovered = ledger.reconcile_proven_no_contact_interruption(
        recorded_at=STARTED + timedelta(microseconds=3)
    )

    assert recovered.kind is AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    reopened = ImmutableAttemptLedger(
        ledger.base_path.parents[3],
        ledger.base_path,
        run_id=ledger.run_id,
        plan_sha256=ledger.plan_sha256,
        create_missing_directories=False,
    )
    published = reopened.summarize(
        require_complete=False,
        recorded_at=STARTED + timedelta(microseconds=4),
    )
    attempt = reopened.verified_adapter_attempts(require_complete=False)[0]
    assert attempt.outcome.outcome is AdapterOutcome.RETRYABLE_FAILURE
    assert attempt.outcome.detail_code == "RECOVERED_VERIFIED_NO_CONTACT_INTERRUPTION"
    assert published.summary.authority_consumed is False


@pytest.mark.parametrize(
    "disposition",
    (EgressDisposition.CONTACTED, None),
)
def test_crash_with_contact_or_unknown_contact_seals_and_never_resumes(
    tmp_path: Path,
    disposition: EgressDisposition | None,
) -> None:
    suffix = "contacted" if disposition is EgressDisposition.CONTACTED else "unknown"
    ledger = _ledger(tmp_path, run_id=f"ir-i1-recover-{suffix}")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(
        adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=1),
    )
    if disposition is not None:
        ledger.record_egress_disposition(
            egress,
            disposition,
            recorded_at=STARTED + timedelta(microseconds=2),
        )

    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.CONTACT_OR_UNKNOWN
    published = ledger.summarize(
        require_complete=False,
        recorded_at=STARTED + timedelta(microseconds=3),
    )

    assert published.summary.complete is False
    assert published.summary.authority_consumed is True
    assert published.summary.contact_possible_count == (disposition is None)
    assert published.summary.contacted_count == (disposition is EgressDisposition.CONTACTED)
    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.SEALED_INCOMPLETE
    with pytest.raises(ImmutableWriteError, match="sealed"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED + timedelta(microseconds=4),
        )


def test_three_proven_no_contact_failures_exhaust_scope_without_consuming_authority(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-recover-exhausted")
    for offset in range(3):
        adapter = ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED + timedelta(microseconds=offset * 3),
        )
        egress = ledger.reserve_egress(
            adapter,
            endpoint_identity_for("XLK"),
            STARTED + timedelta(microseconds=offset * 3 + 1),
        )
        ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=STARTED + timedelta(microseconds=offset * 3 + 2),
        )
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.RETRYABLE_FAILURE,
            recorded_at=STARTED + timedelta(microseconds=offset * 3 + 2),
        )

    assert ledger.recovery_state().kind is AttemptLedgerRecoveryKind.EXHAUSTED_NO_CONTACT
    published = ledger.summarize(
        require_complete=False,
        recorded_at=STARTED + timedelta(microseconds=10),
    )
    assert published.summary.authority_consumed is False
    assert published.summary.no_contact_count == 3


def test_synthetic_success_can_retain_proven_no_contact(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-no-contact-success")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED,
    )

    ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.SUCCEEDED,
        recorded_at=STARTED,
    )
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)

    assert published.summary.no_contact_count == 1
    assert published.summary.authority_consumed is False
    attempt = ledger.verified_adapter_attempts(require_complete=False)[0]
    assert attempt.outcome.outcome is AdapterOutcome.SUCCEEDED
    assert attempt.egress_disposition is not None
    assert attempt.egress_disposition.disposition is EgressDisposition.NO_CONTACT


def test_failed_adapter_conservatively_closes_missing_egress_disposition(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-missing-disposition")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    outcome = ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.TERMINAL_FAILURE,
        recorded_at=STARTED,
    )
    assert outcome.outcome is AdapterOutcome.TERMINAL_FAILURE
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    assert published.summary.contact_possible_count == 1
    assert published.summary.authority_consumed is True


def test_reopened_ledger_rejects_summary_that_does_not_reconcile_events(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-summary-tamper")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
        recorded_at=STARTED,
    )
    ledger.summarize(require_complete=False, recorded_at=STARTED)
    summary_path = ledger.base_path / "summary.json"
    document = json.loads(summary_path.read_bytes())
    document["logical_request_count"] = 19
    summary_path.write_bytes(
        json.dumps(document, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()
    )

    with pytest.raises(ImmutableWriteError, match="does not reconcile"):
        ImmutableAttemptLedger(
            ledger.base_path.parents[3],
            ledger.base_path,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
        )


def test_backward_event_times_fail_before_any_new_ledger_file_is_persisted(
    tmp_path: Path,
) -> None:
    egress_ledger = _ledger(tmp_path, run_id="ir-i1-chronology-egress")
    egress_adapter = egress_ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    with pytest.raises(ImmutableWriteError, match="egress reservation chronology"):
        egress_ledger.reserve_egress(
            egress_adapter,
            endpoint_identity_for("XLK"),
            STARTED - timedelta(microseconds=1),
        )
    assert not list((egress_ledger.base_path / "egress/reservations").glob("*.json"))

    disposition_ledger = _ledger(tmp_path, run_id="ir-i1-chronology-disposition")
    disposition_adapter = disposition_ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = disposition_ledger.reserve_egress(
        disposition_adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=2),
    )
    with pytest.raises(ImmutableWriteError, match="disposition chronology"):
        disposition_ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=STARTED + timedelta(microseconds=1),
        )
    assert not list((disposition_ledger.base_path / "egress/dispositions").glob("*.json"))

    outcome_ledger = _ledger(tmp_path, run_id="ir-i1-chronology-outcome")
    outcome_adapter = outcome_ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    outcome_egress = outcome_ledger.reserve_egress(
        outcome_adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=1),
    )
    outcome_ledger.record_egress_disposition(
        outcome_egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED + timedelta(microseconds=3),
    )
    with pytest.raises(ImmutableWriteError, match="outcome chronology"):
        outcome_ledger.record_adapter_outcome(
            outcome_adapter,
            AdapterOutcome.SUCCEEDED,
            recorded_at=STARTED + timedelta(microseconds=2),
        )
    assert not list((outcome_ledger.base_path / "adapter/outcomes").glob("*.json"))

    summary_ledger = _ledger(tmp_path, run_id="ir-i1-chronology-summary")
    summary_adapter = summary_ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    summary_ledger.reserve_egress(
        summary_adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=2),
    )
    with pytest.raises(ImmutableWriteError, match="summary chronology"):
        summary_ledger.summarize(
            require_complete=False,
            recorded_at=STARTED + timedelta(microseconds=1),
        )
    assert not (summary_ledger.base_path / "summary.json").exists()
    assert not list((summary_ledger.base_path / "egress/dispositions").glob("*.json"))


@pytest.mark.parametrize(
    ("relative_path", "timestamp_field", "tampered_at", "message"),
    (
        (
            "egress/reservations/000001.json",
            "reserved_at",
            STARTED - timedelta(microseconds=1),
            "egress reservation lineage",
        ),
        (
            "egress/dispositions/000001.json",
            "recorded_at",
            STARTED,
            "egress disposition lineage",
        ),
        (
            "adapter/outcomes/000001.json",
            "recorded_at",
            STARTED + timedelta(microseconds=1),
            "outcome chronology",
        ),
        (
            "summary.json",
            "recorded_at",
            STARTED + timedelta(microseconds=2),
            "summary chronology",
        ),
    ),
)
def test_reopened_ledger_rejects_canonical_backward_timestamp_tampering(
    tmp_path: Path,
    relative_path: str,
    timestamp_field: str,
    tampered_at: datetime,
    message: str,
) -> None:
    ledger = _ledger(tmp_path, run_id="ir-i1-chronology-tamper")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(
        adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=1),
    )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED + timedelta(microseconds=2),
    )
    ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.SUCCEEDED,
        recorded_at=STARTED + timedelta(microseconds=3),
    )
    ledger.summarize(
        require_complete=False,
        recorded_at=STARTED + timedelta(microseconds=4),
    )
    target = ledger.base_path / Path(relative_path)
    document = json.loads(target.read_bytes())
    document[timestamp_field] = tampered_at.isoformat().replace("+00:00", "Z")
    target.write_bytes(
        json.dumps(
            document,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    )

    with pytest.raises(ImmutableWriteError, match=message):
        ImmutableAttemptLedger(
            ledger.base_path.parents[3],
            ledger.base_path,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
        )


def test_ledger_models_reject_malformed_lineage_and_non_utc_timestamps(tmp_path: Path) -> None:
    """Every persisted model rejects malformed identities before it can be replayed."""
    ledger = _ledger(tmp_path, run_id="ir-i1-model-boundaries")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(
        adapter,
        endpoint_identity_for("XLK"),
        STARTED + timedelta(microseconds=1),
    )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.NO_CONTACT,
        recorded_at=STARTED + timedelta(microseconds=2),
    )
    outcome = ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.RETRYABLE_FAILURE,
        detail_code="SYNTHETIC_RETRY",
        recorded_at=STARTED + timedelta(microseconds=3),
    )
    summary = ledger.summarize(
        require_complete=False,
        recorded_at=STARTED + timedelta(microseconds=4),
    ).summary

    def invalid(model: BaseModel, update: dict[str, object], message: str) -> None:
        document = model.model_dump(mode="python")
        document.update(update)
        with pytest.raises(ValidationError, match=message):
            type(model).model_validate(document, strict=True)

    invalid(adapter, {"run_id": "not a governed id!"}, "run identity")
    invalid(adapter, {"plan_sha256": "a" * 64}, "plan SHA-256")
    invalid(adapter, {"reservation_id": "wrong-prefix"}, "reservation identity")
    invalid(adapter, {"reserved_at": datetime(2026, 9, 7, 4, 0)}, "timezone-aware")
    invalid(
        adapter,
        {"reserved_at": STARTED.astimezone(timezone(timedelta(hours=-4)))},
        "recorded in UTC",
    )
    invalid(egress, {"reservation_id": "wrong-prefix"}, "reservation identity")
    invalid(outcome, {"detail_code": "contains spaces"}, "detail code")
    invalid(summary, {"summary_id": "wrong-prefix"}, "summary identity")
    invalid(summary, {"adapter_event_aggregate_sha256": "0" * 63}, "aggregate SHA-256")

    with pytest.raises(ValueError, match=r"outside mrie\.core19"):
        endpoint_identity_for("NOT_CORE19")


def test_ledger_public_operations_fail_closed_for_foreign_or_illegal_evidence(
    tmp_path: Path,
) -> None:
    """The public ledger API rejects foreign objects and illegal transition order."""
    root = create_governed_root(tmp_path / "constructor-project")
    base = root / "data/synthetic/attempts/constructor"
    with pytest.raises(ImmutableWriteError, match="run identity"):
        ImmutableAttemptLedger(root, base, run_id="bad run", plan_sha256=PLAN_SHA256)
    with pytest.raises(ImmutableWriteError, match="plan SHA-256"):
        ImmutableAttemptLedger(root, base, run_id="valid-run", plan_sha256="a" * 64)
    with pytest.raises(ImmutableWriteError, match="creation mode"):
        ImmutableAttemptLedger(
            root,
            base,
            run_id="valid-run",
            plan_sha256=PLAN_SHA256,
            create_missing_directories=cast(bool, 1),
        )
    blocking_file = root / "data/synthetic/attempts/not-a-directory"
    blocking_file.parent.mkdir(parents=True)
    blocking_file.write_bytes(b"occupied")
    with pytest.raises(ImmutableWriteError, match="initialize"):
        ImmutableAttemptLedger(
            root,
            blocking_file,
            run_id="valid-run",
            plan_sha256=PLAN_SHA256,
        )

    ledger = _ledger(tmp_path / "api", run_id="ir-i1-api-boundaries")
    with pytest.raises(ImmutableWriteError, match=r"outside mrie\.core19"):
        ledger.reserve_adapter(
            symbol="NOT_CORE19",
            logical_request_ordinal=1,
            endpoint_identity="https://example.invalid",
            started_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="logical-request ordinal"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=2,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="endpoint identity"):
        ledger.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity="https://example.invalid",
            started_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="governed order"):
        ledger.reserve_adapter(
            symbol="XLF",
            logical_request_ordinal=2,
            endpoint_identity=endpoint_identity_for("XLF"),
            started_at=STARTED,
        )

    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    assert ledger.has_egress_reservation(adapter) is False
    assert ledger.egress_disposition_for(adapter) is None
    foreign_adapter = adapter.model_copy(
        update={"reservation_id": "adapter-attempt-000000000000000000000000"}
    )
    for operation in (
        ledger.has_egress_reservation,
        ledger.egress_disposition_for,
    ):
        with pytest.raises(ImmutableWriteError, match="foreign or changed"):
            operation(foreign_adapter)
    with pytest.raises(ImmutableWriteError, match="lacks an adapter reservation"):
        ledger.reserve_egress(
            cast(AdapterAttemptReservation, object()),
            endpoint_identity_for("XLK"),
            STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="foreign or changed"):
        ledger.reserve_egress(foreign_adapter, endpoint_identity_for("XLK"), STARTED)
    with pytest.raises(ImmutableWriteError, match="frozen endpoint"):
        ledger.reserve_egress(adapter, "https://example.invalid", STARTED)
    with pytest.raises(ImmutableWriteError, match="lacks egress evidence"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.SUCCEEDED,
            recorded_at=STARTED,
        )

    egress = ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    with pytest.raises(ImmutableWriteError, match="disposition is invalid"):
        ledger.record_egress_disposition(
            egress,
            cast(EgressDisposition, "NO_CONTACT"),
            recorded_at=STARTED,
        )
    foreign_egress = egress.model_copy(
        update={"reservation_id": "http-egress-000000000000000000000000"}
    )
    with pytest.raises(ImmutableWriteError, match="foreign or changed"):
        ledger.record_egress_disposition(
            foreign_egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=STARTED,
        )
    ledger.record_egress_disposition(
        egress,
        EgressDisposition.CONTACT_POSSIBLE,
        recorded_at=STARTED,
    )
    assert ledger.egress_disposition_for(adapter) is EgressDisposition.CONTACT_POSSIBLE
    with pytest.raises(ImmutableWriteError, match="already recorded"):
        ledger.record_egress_disposition(
            egress,
            EgressDisposition.NO_CONTACT,
            recorded_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="requires a proven egress disposition"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.SUCCEEDED,
            recorded_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="outcome is invalid"):
        ledger.record_adapter_outcome(
            adapter,
            cast(AdapterOutcome, "RETRYABLE_FAILURE"),
            recorded_at=STARTED,
        )
    outcome = ledger.record_adapter_outcome(
        adapter,
        AdapterOutcome.RETRYABLE_FAILURE,
        recorded_at=STARTED,
    )
    with pytest.raises(ImmutableWriteError, match="already recorded"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.RETRYABLE_FAILURE,
            recorded_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="cannot follow an adapter outcome"):
        ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    assert outcome.reservation_id == adapter.reservation_id

    with pytest.raises(ImmutableWriteError, match=r"outside mrie\.core19"):
        ledger.adapter_attempt_count_for("NOT_CORE19")
    with pytest.raises(ImmutableWriteError, match="Prior adapter attempt"):
        pending = _ledger(tmp_path / "pending", run_id="ir-i1-pending")
        pending.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )
        pending.reserve_adapter(
            symbol="XLK",
            logical_request_ordinal=1,
            endpoint_identity=endpoint_identity_for("XLK"),
            started_at=STARTED,
        )


def test_ledger_summary_and_recovery_read_boundaries_refuse_incomplete_identity(
    tmp_path: Path,
) -> None:
    empty = _ledger(tmp_path / "empty", run_id="ir-i1-empty-summary")
    assert empty.reconcile_proven_no_contact_interruption(recorded_at=STARTED).kind is (
        AttemptLedgerRecoveryKind.EMPTY
    )
    with pytest.raises(ImmutableWriteError, match="completeness mode"):
        empty.summarize(require_complete=cast(bool, 1), recorded_at=STARTED)
    with pytest.raises(ImmutableWriteError, match="cannot publish COMPLETE"):
        empty.summarize(require_complete=True, recorded_at=STARTED)
    with pytest.raises(ImmutableWriteError, match="publication identity"):
        empty.verify_summary(cast(PublishedAttemptLedgerSummary, object()))

    incomplete = empty.summarize(require_complete=False, recorded_at=STARTED)
    with pytest.raises(ImmutableWriteError, match="completeness mode"):
        empty.verify_summary(incomplete, require_complete=cast(bool, 1))
    with pytest.raises(ImmutableWriteError, match="incomplete"):
        empty.verify_summary(incomplete, require_complete=True)
    with pytest.raises(ImmutableWriteError, match="completeness mode"):
        empty.verified_adapter_attempts(require_complete=cast(bool, 1))
    with pytest.raises(ImmutableWriteError, match="incomplete"):
        empty.verified_adapter_attempts(require_complete=True)

    no_summary = _ledger(tmp_path / "no-summary", run_id="ir-i1-no-summary")
    with pytest.raises(ImmutableWriteError, match="has not been published"):
        no_summary.verify_summary(incomplete, require_complete=False)
    with pytest.raises(ImmutableWriteError, match="has not been published"):
        no_summary.verified_adapter_attempts(require_complete=False)

    pending = _ledger(tmp_path / "missing-outcome", run_id="ir-i1-missing-outcome")
    pending.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    pending.summarize(require_complete=False, recorded_at=STARTED)
    with pytest.raises(ImmutableWriteError, match="lacks terminal outcome"):
        pending.verified_adapter_attempts(require_complete=False)

    reconciled = _ledger(tmp_path / "reconciled", run_id="ir-i1-reconciled")
    reservation = reconciled.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    reconciled.record_adapter_outcome(
        reservation,
        AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
        recorded_at=STARTED,
    )
    assert reconciled.reconcile_proven_no_contact_interruption(recorded_at=STARTED).kind is (
        AttemptLedgerRecoveryKind.RESUMABLE_NO_CONTACT
    )


@pytest.mark.parametrize(
    "corruption",
    ("unapproved-path", "invalid-json", "noncanonical-json", "ordinal-path", "foreign-lineage"),
)
def test_reopen_rejects_structurally_corrupted_event_namespace(
    tmp_path: Path,
    corruption: str,
) -> None:
    """Reopening re-authenticates both the event namespace and canonical payload."""
    ledger = _ledger(tmp_path / corruption, run_id=f"ir-i1-event-{corruption}")
    ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    original = ledger.base_path / "adapter/reservations/000001.json"
    expected = ""
    if corruption == "unapproved-path":
        (ledger.base_path / "adapter/reservations/not-approved.json").write_bytes(
            original.read_bytes()
        )
        expected = "unapproved event path"
    elif corruption == "invalid-json":
        original.write_bytes(b"{}")
        expected = "invalid event"
    elif corruption == "noncanonical-json":
        original.write_text(
            json.dumps(json.loads(original.read_bytes()), indent=2), encoding="utf-8"
        )
        expected = "not canonical JSON"
    elif corruption == "ordinal-path":
        original.rename(original.with_name("000002.json"))
        expected = "ordinal does not match"
    else:
        document = json.loads(original.read_bytes())
        document["run_id"] = "foreign-run"
        original.write_bytes(
            json.dumps(document, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()
        )
        expected = "foreign run or plan"

    with pytest.raises(ImmutableWriteError, match=expected):
        ImmutableAttemptLedger(
            ledger.base_path.parents[3],
            ledger.base_path,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
        )


@pytest.mark.parametrize("corruption", ("invalid", "noncanonical", "foreign-lineage"))
def test_reopen_rejects_corrupted_terminal_summary(
    tmp_path: Path,
    corruption: str,
) -> None:
    ledger = _ledger(tmp_path / corruption, run_id=f"ir-i1-summary-{corruption}")
    published = ledger.summarize(require_complete=False, recorded_at=STARTED)
    summary_path = published.path
    if corruption == "invalid":
        summary_path.write_bytes(b"{}")
        expected = "invalid summary"
    elif corruption == "noncanonical":
        summary_path.write_text(
            json.dumps(json.loads(summary_path.read_bytes()), indent=2), encoding="utf-8"
        )
        expected = "not canonical JSON"
    else:
        document = json.loads(summary_path.read_bytes())
        document["run_id"] = "foreign-run"
        summary_path.write_bytes(
            json.dumps(document, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode()
        )
        expected = "foreign run or plan"

    with pytest.raises(ImmutableWriteError, match=expected):
        ImmutableAttemptLedger(
            ledger.base_path.parents[3],
            ledger.base_path,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
        )


def test_reopen_rejects_unsafe_namespace_entries_and_wraps_inventory_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    unapproved = _ledger(tmp_path / "directory", run_id="ir-i1-unapproved-directory")
    (unapproved.base_path / "unexpected").mkdir()
    with pytest.raises(ImmutableWriteError, match="unapproved directory"):
        ImmutableAttemptLedger(
            unapproved.base_path.parents[3],
            unapproved.base_path,
            run_id=unapproved.run_id,
            plan_sha256=unapproved.plan_sha256,
        )

    linked = _ledger(tmp_path / "hardlink", run_id="ir-i1-hardlink")
    linked.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    original = linked.base_path / "adapter/reservations/000001.json"
    os.link(original, original.with_name("000002.json"))
    with pytest.raises(ImmutableWriteError, match="Cannot reconcile"):
        ImmutableAttemptLedger(
            linked.base_path.parents[3],
            linked.base_path,
            run_id=linked.run_id,
            plan_sha256=linked.plan_sha256,
        )

    reparse = _ledger(tmp_path / "reparse", run_id="ir-i1-reparse")
    with monkeypatch.context() as patch:
        patch.setattr(ledger_module, "is_reparse_stat", lambda _stat: True)
        with pytest.raises(ImmutableWriteError, match="reparse point"):
            ImmutableAttemptLedger(
                reparse.base_path.parents[3],
                reparse.base_path,
                run_id=reparse.run_id,
                plan_sha256=reparse.plan_sha256,
            )

    inventory_failure = _ledger(tmp_path / "inventory", run_id="ir-i1-inventory-failure")

    class RaisingInventoryContext:
        def __enter__(self) -> tuple[object, ...]:
            raise OSError("synthetic inventory read failure")

        def __exit__(self, *_args: object) -> None:
            return None

    with monkeypatch.context() as patch:
        patch.setattr(
            ledger_module,
            "hold_governed_directory_inventory",
            lambda *_args, **_kwargs: RaisingInventoryContext(),
        )
        with pytest.raises(ImmutableWriteError, match="Cannot reconcile"):
            ImmutableAttemptLedger(
                inventory_failure.base_path.parents[3],
                inventory_failure.base_path,
                run_id=inventory_failure.run_id,
                plan_sha256=inventory_failure.plan_sha256,
            )


def test_state_reconciliation_and_event_publication_reject_impossible_transitions(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ledger = _ledger(tmp_path / "state", run_id="ir-i1-state-boundaries")
    adapter = ledger.reserve_adapter(
        symbol="XLK",
        logical_request_ordinal=1,
        endpoint_identity=endpoint_identity_for("XLK"),
        started_at=STARTED,
    )
    egress = ledger.reserve_egress(adapter, endpoint_identity_for("XLK"), STARTED)
    with pytest.raises(ImmutableWriteError, match="ordinals are not contiguous"):
        ledger._validate_state(
            [adapter.model_copy(update={"adapter_attempt_ordinal": 2})],
            [],
            [],
            [],
        )
    with pytest.raises(ImmutableWriteError, match="identity or ordering"):
        ledger._validate_state(
            [adapter.model_copy(update={"endpoint_identity": "https://example.invalid"})],
            [],
            [],
            [],
        )
    foreign_outcome = AdapterOutcomeRecord(
        reservation_id="adapter-attempt-000000000000000000000000",
        run_id=ledger.run_id,
        plan_sha256=ledger.plan_sha256,
        adapter_attempt_ordinal=1,
        outcome=AdapterOutcome.RETRYABLE_FAILURE,
        recorded_at=STARTED,
    )
    with pytest.raises(ImmutableWriteError, match="does not bind one reservation"):
        ledger._validate_state([adapter], [foreign_outcome], [], [])
    with pytest.raises(ImmutableWriteError, match="egress ordinals are not contiguous"):
        ledger._validate_state(
            [adapter],
            [],
            [egress.model_copy(update={"actual_http_ordinal": 2})],
            [],
        )
    following, _following_outcome = _forged_state_attempt(
        ledger,
        "XLK",
        adapter_ordinal=2,
        symbol_attempt_ordinal=2,
    )
    with pytest.raises(ImmutableWriteError, match="unterminated adapter attempt"):
        ledger._validate_state([adapter, following], [], [], [])

    def outcome(kind: AdapterOutcome) -> AdapterOutcomeRecord:
        return AdapterOutcomeRecord(
            reservation_id=adapter.reservation_id,
            run_id=ledger.run_id,
            plan_sha256=ledger.plan_sha256,
            adapter_attempt_ordinal=1,
            outcome=kind,
            recorded_at=STARTED,
        )

    with pytest.raises(ImmutableWriteError, match="pre-egress outcome has HTTP egress"):
        ledger._validate_state(
            [adapter],
            [outcome(AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE)],
            [egress],
            [],
        )
    with pytest.raises(ImmutableWriteError, match="lacks a proven egress disposition"):
        ledger._validate_state(
            [adapter],
            [outcome(AdapterOutcome.SUCCEEDED)],
            [egress],
            [],
        )
    with pytest.raises(ImmutableWriteError, match="precedes its egress disposition"):
        ledger._validate_state(
            [adapter],
            [outcome(AdapterOutcome.RETRYABLE_FAILURE)],
            [egress],
            [],
        )

    foreign_adapter = adapter.model_copy(
        update={"reservation_id": "adapter-attempt-000000000000000000000000"}
    )
    with pytest.raises(ImmutableWriteError, match="foreign or changed"):
        ledger.record_adapter_outcome(
            foreign_adapter,
            AdapterOutcome.RETRYABLE_FAILURE,
            recorded_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="chronology is invalid"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.RETRYABLE_FAILURE,
            recorded_at=STARTED - timedelta(microseconds=1),
        )
    with pytest.raises(ImmutableWriteError, match="pre-egress outcome cannot have egress"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.LOCAL_PRE_EGRESS_FAILURE,
            recorded_at=STARTED,
        )
    with pytest.raises(ImmutableWriteError, match="cannot precede its egress disposition"):
        ledger.record_adapter_outcome(
            adapter,
            AdapterOutcome.SUCCEEDED,
            recorded_at=STARTED,
        )

    write_failure = _ledger(tmp_path / "write", run_id="ir-i1-write-reverify")
    original_read = governed_read_bytes

    def mismatched_read(path: Path, root: Path, *, required: bool = True) -> bytes | None:
        if "adapter" in path.parts and path.suffix == ".json":
            return b"changed"
        if required:
            return original_read(path, root)
        return original_read(path, root, required=False)

    with monkeypatch.context() as patch:
        patch.setattr(ledger_module, "safe_read_bytes", mismatched_read)
        with pytest.raises(ImmutableWriteError, match="event verification failed"):
            write_failure.reserve_adapter(
                symbol="XLK",
                logical_request_ordinal=1,
                endpoint_identity=endpoint_identity_for("XLK"),
                started_at=STARTED,
            )

    duplicate_write = _ledger(tmp_path / "duplicate", run_id="ir-i1-duplicate-write")

    def collide(*_args: object, **_kwargs: object) -> Path:
        raise FileExistsError("synthetic collision")

    with monkeypatch.context() as patch:
        patch.setattr(ledger_module, "safe_write_new_bytes", collide)
        with pytest.raises(ImmutableWriteError, match="identity was already used"):
            duplicate_write.reserve_adapter(
                symbol="XLK",
                logical_request_ordinal=1,
                endpoint_identity=endpoint_identity_for("XLK"),
                started_at=STARTED,
            )

    with pytest.raises(ImmutableWriteError, match="unknown event type"):
        ledger._remember_event("unknown.json", b"{}", cast(BaseModel, object()))
