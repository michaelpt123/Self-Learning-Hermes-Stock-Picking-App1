"""Offline lifecycle tests for the one-shot Checkpoint 3B core backfill."""

from __future__ import annotations

import hashlib
import inspect
import json
import os
import subprocess
from contextlib import nullcontext
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest

from mrie.errors import (
    ImmutableWriteError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceRequestError,
    SourceResponseError,
)
from mrie.settings import Settings, load_settings
from mrie.sources import acquisition
from mrie.sources.acquisition import RuntimeEvidence, build_backfill_window, run_core_backfill
from mrie.sources.manifests import (
    ImmutableManifestStore,
    ManifestModel,
    PublishedManifest,
    run_manifest_identity,
)
from mrie.sources.models import HistoryRequest, ProviderPage, SourceManifest, SourceManifestStatus
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure
from mrie.sources.storage import StoredPayload
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from tests.support import create_governed_root

NOW = datetime(2026, 8, 30, 16, 0, tzinfo=UTC)
CUTOFF = date(2026, 8, 28)
RUNTIME = RuntimeEvidence(
    code_identity="a" * 40,
    dependency_lock_sha256="B" * 64,
    warehouse_schema_version=1,
)
REGULAR_GIT_STAGE = f"100644 {'b' * 40} 0\tAGENTS.md\0"


@dataclass(slots=True)
class AdvancingClock:
    """Deterministic aware clock that returns a new instant on every call."""

    value: datetime = NOW
    step: timedelta = timedelta(microseconds=1)

    def __call__(self) -> datetime:
        observed = self.value
        self.value += self.step
        return observed


@dataclass(frozen=True, slots=True)
class FakeReceipt:
    symbol: str
    safe_url: str
    payload: bytes
    content_type: str
    content_sha256: str
    byte_count: int
    retrieval_started_at: datetime
    retrieval_time: datetime


@dataclass(frozen=True, slots=True)
class FakePending:
    request: HistoryRequest
    receipt: FakeReceipt
    page: ProviderPage
    fail_alignment: bool = False
    failure_kind: ProviderFailureKind | None = None

    def to_provider_page(self) -> ProviderPage:
        if self.failure_kind is not None:
            raise ProviderRequestFailure(self.failure_kind)
        if self.fail_alignment:
            raise SourceResponseError("synthetic alignment failure")
        return self.page


class FakeClient:
    def __init__(
        self,
        session_dates: tuple[date, ...],
        *,
        fail_symbol: str | None = None,
        fail_close: bool = False,
        close_error: BaseException | None = None,
        retry_symbol: str | None = None,
        retry_failures: int = 0,
        pre_response_failure_symbol: str | None = None,
        pre_response_failures: int = 0,
        constant_retry_payload: bool = False,
        retry_error_content_type: str | None = None,
    ) -> None:
        self._session_dates = session_dates
        self._fail_symbol = fail_symbol
        self._fail_close = fail_close
        self._close_error = close_error
        self._retry_symbol = retry_symbol
        self._retry_failures = retry_failures
        self._pre_response_failure_symbol = pre_response_failure_symbol
        self._pre_response_failures = pre_response_failures
        self._constant_retry_payload = constant_retry_payload
        self._retry_error_content_type = retry_error_content_type
        self._attempt_counts: dict[str, int] = {}
        self.symbols: list[str] = []
        self.closed = False

    def fetch(self, request: HistoryRequest) -> FakePending:
        self.symbols.append(request.symbol)
        attempt_number = self._attempt_counts.get(request.symbol, 0) + 1
        self._attempt_counts[request.symbol] = attempt_number
        if (
            request.symbol == self._pre_response_failure_symbol
            and attempt_number <= self._pre_response_failures
        ):
            raise ProviderRequestFailure(ProviderFailureKind.TIMEOUT)
        aligned_payload = _aligned_payload(request.symbol, self._session_dates)
        raw_payload = json.dumps(
            {
                "chart": {
                    "result": [
                        {
                            "meta": {
                                "symbol": request.symbol,
                                "attempt": (1 if self._constant_retry_payload else attempt_number),
                            }
                        }
                    ],
                    "error": None,
                }
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        safe_url = f"https://query2.finance.yahoo.com/v8/finance/chart/{request.symbol}"
        is_retry_failure = (
            request.symbol == self._retry_symbol and attempt_number <= self._retry_failures
        )
        receipt = FakeReceipt(
            symbol=request.symbol,
            safe_url=safe_url,
            payload=raw_payload,
            content_type=(
                self._retry_error_content_type
                if is_retry_failure and self._retry_error_content_type is not None
                else "application/json"
            ),
            content_sha256=hashlib.sha256(raw_payload).hexdigest().upper(),
            byte_count=len(raw_payload),
            retrieval_started_at=NOW,
            retrieval_time=NOW,
        )
        page = ProviderPage(
            cursor=None,
            next_cursor=None,
            payload=aligned_payload,
            content_type="application/json",
            request_identity=safe_url,
            final_url=safe_url,
            retrieval_started_at=NOW,
            retrieval_time=NOW,
            complete=True,
        )
        return FakePending(
            request=request,
            receipt=receipt,
            page=page,
            fail_alignment=request.symbol == self._fail_symbol,
            failure_kind=(ProviderFailureKind.THROTTLED if is_retry_failure else None),
        )

    def close(self) -> None:
        self.closed = True
        if self._fail_close:
            raise SourceRequestError("synthetic close failure")
        if self._close_error is not None:
            raise self._close_error


def _aligned_payload(symbol: str, session_dates: tuple[date, ...]) -> bytes:
    rows = []
    for index, session_date in enumerate(session_dates):
        base = 100.0 + index / 100.0
        rows.append(
            {
                "Date": session_date.isoformat(),
                "Open": base,
                "High": base + 2.0,
                "Low": base - 1.0,
                "Close": base + 1.0,
                "Adj Close": base + 0.5,
                "Volume": 1_000_000 + index,
                "Dividends": 0.0,
                "Stock Splits": 0.0,
                "Capital Gains": None,
            }
        )
    return json.dumps(
        {
            "schema_version": "mrie.yfinance_payload.v1",
            "symbol": symbol,
            "history_basis": "LATEST_REVISED_HISTORY",
            "interval": "1d",
            "auto_adjust": False,
            "actions": True,
            "rows": rows,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Settings, tuple[date, ...]]:
    root = create_governed_root(tmp_path / "project")
    live = load_settings(
        root=root,
        explicit={"source": {"network_enabled": True}},
        environment={},
        expected_root=None,
    )
    offline = live.model_copy(
        update={"source": live.source.model_copy(update={"network_enabled": False})}
    )
    monkeypatch.setattr(acquisition, "load_settings", lambda **_kwargs: offline)
    monkeypatch.setattr(acquisition, "collect_runtime_evidence", lambda _settings: RUNTIME)
    monkeypatch.setattr(
        acquisition,
        "validate_yahoo_chart_v8",
        lambda _payload, _request, _parsed: None,
    )
    window = build_backfill_window(live, CUTOFF, now=NOW)
    return live, tuple(item.session_date for item in window.sessions)


def _disable_runtime_directory_guards(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace retained directory guards only in synthetic runtime-evidence tests."""
    monkeypatch.setattr(
        acquisition,
        "hold_governed_directory",
        lambda *_args, **_kwargs: nullcontext(),
    )
    monkeypatch.setattr(
        acquisition,
        "hold_governed_directory_inventory",
        lambda *_args, **_kwargs: nullcontext(()),
    )


def _snapshot_files(root: Path) -> list[Path]:
    directory = root / "data/raw/yahoo/manifests/snapshots"
    return [] if not directory.exists() else list(directory.rglob("*.json"))


def _source_manifest_payloads(root: Path) -> list[dict[str, object]]:
    directory = root / "data/raw/yahoo/manifests/sources"
    if not directory.exists():
        return []
    return [json.loads(path.read_text(encoding="utf-8")) for path in directory.rglob("*.json")]


def _run_manifest_payloads(root: Path) -> list[dict[str, object]]:
    directory = root / "data/raw/yahoo/manifests/runs"
    if not directory.exists():
        return []
    return [json.loads(path.read_text(encoding="utf-8")) for path in directory.rglob("*.json")]


def _manifest_identity_path(root: Path, kind: str, identity: str) -> Path:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest().upper()
    return (
        root / "data/raw/yahoo/manifests" / kind / "identity-sha256" / digest[:2] / f"{digest}.json"
    )


def _track_source_publish_submissions(
    monkeypatch: pytest.MonkeyPatch,
    *,
    reject_suffix: str | None = None,
) -> list[str]:
    """Track source-manifest submissions and optionally reject one identity."""
    submitted: list[str] = []
    original_publish = ImmutableManifestStore.publish

    def tracked_publish(
        store: ImmutableManifestStore,
        manifest: ManifestModel,
    ) -> PublishedManifest:
        if isinstance(manifest, SourceManifest):
            submitted.append(manifest.source_manifest_id)
            if reject_suffix is not None and manifest.source_manifest_id.endswith(reject_suffix):
                raise ImmutableWriteError("synthetic terminal source evidence failure")
        return original_publish(store, manifest)

    monkeypatch.setattr(ImmutableManifestStore, "publish", tracked_publish)
    return submitted


def test_success_publishes_exact_core_snapshot_last(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates)
    validated: list[str] = []

    def raw_validator(_payload: bytes, request: HistoryRequest, parsed: object) -> None:
        del parsed
        validated.append(request.symbol)

    monkeypatch.setattr(acquisition, "validate_yahoo_chart_v8", raw_validator)

    result = run_core_backfill(
        settings,
        CUTOFF,
        confirm_yahoo_risk=True,
        client_factory=lambda: client,
        clock=lambda: NOW,
        sleep=lambda _seconds: None,
    )

    assert client.closed is True
    assert tuple(client.symbols) == CORE_UNIVERSE_SYMBOLS
    assert tuple(validated) == CORE_UNIVERSE_SYMBOLS
    assert result.instrument_count == 19
    assert result.session_count_per_symbol == 400
    assert result.total_record_count == 7_600
    assert result.quality_state == "WARN"
    assert result.snapshot_path.exists()
    snapshot = json.loads(result.snapshot_path.read_text(encoding="utf-8"))
    assert snapshot["publication_status"] == "COMPLETE"
    assert snapshot["quality_state"] == "WARN"
    assert len(snapshot["source_manifest_ids"]) == 19
    assert len(snapshot["partitions"]) == 19
    assert not (settings.project.authorized_root / "data/silver").exists()
    assert not (settings.project.authorized_root / "data/gold").exists()

    second_client = FakeClient(session_dates)
    with pytest.raises(SourceAccessNotAuthorizedError, match="already been attempted"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: second_client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )
    assert second_client.symbols == []
    assert second_client.closed is False


def test_default_off_and_missing_acknowledgement_fail_before_client_creation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    live, session_dates = _settings(tmp_path, monkeypatch)
    offline = live.model_copy(
        update={"source": live.source.model_copy(update={"network_enabled": False})}
    )
    created = False

    def factory() -> FakeClient:
        nonlocal created
        created = True
        return FakeClient(session_dates)

    with pytest.raises(SourceAccessNotAuthorizedError, match="acknowledgement"):
        run_core_backfill(
            live,
            CUTOFF,
            confirm_yahoo_risk=False,
            client_factory=factory,
        )
    with pytest.raises(SourceAccessNotAuthorizedError, match="live permit"):
        run_core_backfill(
            offline,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=factory,
        )
    assert created is False


def test_mid_run_failure_preserves_raw_but_publishes_no_complete_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates, fail_symbol="SPY")
    with pytest.raises(SourceRequestError, match="failed safely"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )
    assert client.closed is True
    assert "SPY" in client.symbols
    assert _snapshot_files(settings.project.authorized_root) == []
    assert list((settings.source.raw_path / "responses").rglob("*.json"))


def test_incomplete_session_window_fails_before_raw_schema_acceptance(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates[:-1])

    def unexpected_raw_validation(*_args: object) -> None:
        pytest.fail("raw schema validation must follow exact session reconciliation")

    monkeypatch.setattr(acquisition, "validate_yahoo_chart_v8", unexpected_raw_validation)

    with pytest.raises(SourceRequestError, match="failed safely"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )

    assert client.closed is True
    assert client.symbols == [CORE_UNIVERSE_SYMBOLS[0]]
    assert _snapshot_files(settings.project.authorized_root) == []
    assert {
        payload["status"] for payload in _source_manifest_payloads(settings.project.authorized_root)
    } == {"INVALID"}


def test_typed_close_failure_blocks_complete_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates, fail_close=True)
    with pytest.raises(SourceRequestError, match="failed safely"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )
    assert tuple(client.symbols) == CORE_UNIVERSE_SYMBOLS
    assert _snapshot_files(settings.project.authorized_root) == []


def test_ordinary_close_failure_is_secondary_to_primary_request_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates, fail_symbol="SPY", fail_close=True)

    with pytest.raises(SourceRequestError, match="failed safely") as raised:
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )

    primary = raised.value.__cause__
    assert isinstance(primary, SourceResponseError)
    assert any("live source client also failed during close" in note for note in primary.__notes__)
    assert _snapshot_files(settings.project.authorized_root) == []


def test_close_interruption_preempts_an_ordinary_primary_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        fail_symbol="SPY",
        close_error=KeyboardInterrupt(),
    )

    with pytest.raises(KeyboardInterrupt):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )
    assert _snapshot_files(settings.project.authorized_root) == []


def test_every_retry_response_has_distinct_manifest_and_only_final_enters_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=2,
    )

    result = run_core_backfill(
        settings,
        CUTOFF,
        confirm_yahoo_risk=True,
        client_factory=lambda: client,
        clock=lambda: NOW,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )

    xlk_manifests = sorted(
        (
            payload
            for payload in _source_manifest_payloads(settings.project.authorized_root)
            if str(payload["source_manifest_id"]).startswith(f"source-{result.run_id}-xlk-")
        ),
        key=lambda payload: str(payload["source_manifest_id"]),
    )
    assert [payload["source_manifest_id"] for payload in xlk_manifests] == [
        f"source-{result.run_id}-xlk-attempt-1-invalid",
        f"source-{result.run_id}-xlk-attempt-2-invalid",
        f"source-{result.run_id}-xlk-attempt-3-complete",
    ]
    assert [payload["status"] for payload in xlk_manifests] == [
        "INVALID",
        "INVALID",
        "COMPLETE",
    ]
    assert len({payload["content_sha256"] for payload in xlk_manifests}) == 3
    snapshot = json.loads(result.snapshot_path.read_text(encoding="utf-8"))
    assert f"source-{result.run_id}-xlk-attempt-3-complete" in snapshot["source_manifest_ids"]
    assert not any(
        "xlk-attempt-1" in manifest_id or "xlk-attempt-2" in manifest_id
        for manifest_id in snapshot["source_manifest_ids"]
    )


def test_retry_then_exact_window_failure_uses_stable_attempt_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates[:-1],
        retry_symbol="XLK",
        retry_failures=1,
    )
    submitted = _track_source_publish_submissions(monkeypatch)

    with pytest.raises(SourceRequestError, match="failed safely") as raised:
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    assert isinstance(raised.value.__cause__, SourceResponseError)
    source_payloads = _source_manifest_payloads(settings.project.authorized_root)
    assert len(source_payloads) == 2
    assert {payload["status"] for payload in source_payloads} == {"INVALID"}
    source_ids = sorted(str(payload["source_manifest_id"]) for payload in source_payloads)
    run_id = str(source_payloads[0]["run_id"])
    attempt_1 = f"source-{run_id}-xlk-attempt-1-invalid"
    attempt_2 = f"source-{run_id}-xlk-attempt-2-invalid"
    assert source_ids == [attempt_1, attempt_2]
    assert submitted.count(attempt_1) == 1
    assert submitted.count(attempt_2) == 1
    runs = _run_manifest_payloads(settings.project.authorized_root)
    assert {payload["status"] for payload in runs} == {"STARTED", "FAILED"}
    failed = next(payload for payload in runs if payload["status"] == "FAILED")
    assert failed["input_source_manifest_ids"] == [attempt_2]
    summary = failed["validation_summary"]
    assert isinstance(summary, dict)
    assert summary["invalid_source_manifest_count"] == 1
    assert _snapshot_files(settings.project.authorized_root) == []


def test_retry_then_chart_failure_uses_stable_attempt_evidence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=1,
    )
    sentinel = SourceResponseError("synthetic chart validation failure")

    def reject_chart(*_args: object) -> None:
        raise sentinel

    monkeypatch.setattr(acquisition, "validate_yahoo_chart_v8", reject_chart)
    submitted = _track_source_publish_submissions(monkeypatch)

    with pytest.raises(SourceRequestError, match="failed safely") as raised:
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    assert raised.value.__cause__ is sentinel
    source_payloads = _source_manifest_payloads(settings.project.authorized_root)
    assert len(source_payloads) == 2
    source_ids = sorted(str(payload["source_manifest_id"]) for payload in source_payloads)
    run_id = str(source_payloads[0]["run_id"])
    attempt_1 = f"source-{run_id}-xlk-attempt-1-invalid"
    attempt_2 = f"source-{run_id}-xlk-attempt-2-invalid"
    assert source_ids == [attempt_1, attempt_2]
    assert submitted.count(attempt_1) == 1
    assert submitted.count(attempt_2) == 1
    runs = _run_manifest_payloads(settings.project.authorized_root)
    failed = next(payload for payload in runs if payload["status"] == "FAILED")
    assert failed["input_source_manifest_ids"] == [attempt_2]
    summary = failed["validation_summary"]
    assert isinstance(summary, dict)
    assert summary["invalid_source_manifest_count"] == 1
    assert _snapshot_files(settings.project.authorized_root) == []


def test_terminal_source_evidence_failure_does_not_suppress_failed_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=1,
    )
    sentinel = SourceResponseError("synthetic chart validation failure")

    def reject_chart(*_args: object) -> None:
        raise sentinel

    monkeypatch.setattr(acquisition, "validate_yahoo_chart_v8", reject_chart)
    submitted = _track_source_publish_submissions(
        monkeypatch,
        reject_suffix="-xlk-attempt-2-invalid",
    )

    with pytest.raises(SourceRequestError, match="failed safely") as raised:
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=AdvancingClock(),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    assert raised.value.__cause__ is sentinel
    assert any(
        "Terminal source evidence could not be published safely" in note
        for note in sentinel.__notes__
    )
    source_payloads = _source_manifest_payloads(settings.project.authorized_root)
    assert len(source_payloads) == 1
    attempt_1 = str(source_payloads[0]["source_manifest_id"])
    run_id = str(source_payloads[0]["run_id"])
    attempt_2 = f"source-{run_id}-xlk-attempt-2-invalid"
    assert attempt_1 == f"source-{run_id}-xlk-attempt-1-invalid"
    assert submitted.count(attempt_1) == 1
    assert submitted.count(attempt_2) == 1
    runs = _run_manifest_payloads(settings.project.authorized_root)
    assert {payload["status"] for payload in runs} == {"STARTED", "FAILED"}
    failed = next(payload for payload in runs if payload["status"] == "FAILED")
    assert failed["input_source_manifest_ids"] == []
    summary = failed["validation_summary"]
    assert isinstance(summary, dict)
    assert summary["invalid_source_manifest_count"] == 0
    assert summary["failed_source_manifest_count"] == 0
    assert _snapshot_files(settings.project.authorized_root) == []


def test_exhausted_retries_manifest_every_received_response_without_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=3,
    )

    with pytest.raises(SourceRequestError, match="failed safely"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    xlk_manifests = sorted(
        (
            payload
            for payload in _source_manifest_payloads(settings.project.authorized_root)
            if "-xlk-attempt-" in str(payload["source_manifest_id"])
        ),
        key=lambda payload: str(payload["source_manifest_id"]),
    )
    assert len(xlk_manifests) == 3
    assert {payload["status"] for payload in xlk_manifests} == {"INVALID"}
    assert len({payload["content_sha256"] for payload in xlk_manifests}) == 3
    assert _snapshot_files(settings.project.authorized_root) == []


def test_identical_retry_bodies_share_one_raw_object_without_weakening_lineage(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=2,
        constant_retry_payload=True,
    )

    result = run_core_backfill(
        settings,
        CUTOFF,
        confirm_yahoo_risk=True,
        client_factory=lambda: client,
        clock=lambda: NOW,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )

    xlk_manifests = [
        payload
        for payload in _source_manifest_payloads(settings.project.authorized_root)
        if "-xlk-attempt-" in str(payload["source_manifest_id"])
    ]
    assert len(xlk_manifests) == 3
    assert len({payload["content_sha256"] for payload in xlk_manifests}) == 1
    assert result.snapshot_path.exists()
    raw_files = list((settings.source.raw_path / "responses").rglob("*.json"))
    assert len(raw_files) == len(CORE_UNIVERSE_SYMBOLS)


def test_non_json_retry_body_is_immutably_retained_before_typed_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        retry_symbol="XLK",
        retry_failures=1,
        retry_error_content_type="",
    )

    result = run_core_backfill(
        settings,
        CUTOFF,
        confirm_yahoo_risk=True,
        client_factory=lambda: client,
        clock=lambda: NOW,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )

    assert result.snapshot_path.exists()
    raw_directory = settings.source.raw_path / "responses"
    assert len(list(raw_directory.rglob("*.bin"))) == 1
    assert len(list(raw_directory.rglob("*.json"))) == len(CORE_UNIVERSE_SYMBOLS)
    xlk_manifests = [
        payload
        for payload in _source_manifest_payloads(settings.project.authorized_root)
        if "-xlk-attempt-" in str(payload["source_manifest_id"])
    ]
    assert {payload["status"] for payload in xlk_manifests} == {"INVALID", "COMPLETE"}


def test_pre_response_retry_exhaustion_publishes_failed_source_and_run_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(
        session_dates,
        pre_response_failure_symbol="XLK",
        pre_response_failures=3,
    )

    with pytest.raises(SourceRequestError, match="failed safely"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )

    sources = _source_manifest_payloads(settings.project.authorized_root)
    assert len(sources) == 1
    assert str(sources[0]["source_manifest_id"]).endswith("-xlk-attempt-3-failed")
    assert sources[0]["status"] == "FAILED"
    assert sources[0]["byte_count"] == 0
    runs = _run_manifest_payloads(settings.project.authorized_root)
    assert {payload["status"] for payload in runs} == {"STARTED", "FAILED"}
    failed = next(payload for payload in runs if payload["status"] == "FAILED")
    summary = failed["validation_summary"]
    assert isinstance(summary, dict)
    assert summary["failed_source_manifest_count"] == 1
    run_id = str(failed["run_id"])
    assert _manifest_identity_path(
        settings.project.authorized_root,
        "runs",
        run_manifest_identity(run_id, "STARTED"),
    ).exists()
    assert _manifest_identity_path(
        settings.project.authorized_root,
        "runs",
        run_manifest_identity(run_id, "FAILED"),
    ).exists()
    assert _snapshot_files(settings.project.authorized_root) == []


def test_snapshot_publication_failure_records_later_failed_run_without_snapshot(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings, session_dates = _settings(tmp_path, monkeypatch)
    client = FakeClient(session_dates)

    def reject_snapshot(
        _store: ImmutableManifestStore,
        *_args: object,
        **_kwargs: object,
    ) -> object:
        raise ImmutableWriteError("synthetic snapshot publication failure")

    monkeypatch.setattr(ImmutableManifestStore, "publish_snapshot_last", reject_snapshot)
    with pytest.raises(SourceRequestError, match="terminal publication"):
        run_core_backfill(
            settings,
            CUTOFF,
            confirm_yahoo_risk=True,
            client_factory=lambda: client,
            clock=lambda: NOW,
            sleep=lambda _seconds: None,
        )

    runs = _run_manifest_payloads(settings.project.authorized_root)
    assert {payload["status"] for payload in runs} == {
        "STARTED",
        "COMPLETE",
        "FAILED",
    }
    failed = next(payload for payload in runs if payload["status"] == "FAILED")
    summary = failed["validation_summary"]
    assert isinstance(summary, dict)
    assert summary["complete_source_manifest_count"] == len(CORE_UNIVERSE_SYMBOLS)
    assert summary["failed_source_manifest_count"] == 0
    assert summary["invalid_source_manifest_count"] == 0
    assert _snapshot_files(settings.project.authorized_root) == []


def test_runtime_evidence_and_raw_validation_cannot_be_bypassed_by_callers() -> None:
    parameters = inspect.signature(run_core_backfill).parameters
    assert "runtime_evidence" not in parameters
    assert "_raw_validator" not in parameters


def test_git_subprocess_uses_explicit_local_paths_and_sanitized_environment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    git_dir = root / ".git"
    captured: dict[str, object] = {}
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "external.git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(tmp_path / "external-worktree"))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.fsmonitor")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "hostile-helper")

    def fake_run(arguments: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        captured["arguments"] = arguments
        captured.update(kwargs)
        return subprocess.CompletedProcess(arguments, 0, stdout="ok\n", stderr="")

    monkeypatch.setattr("mrie.sources.acquisition.subprocess.run", fake_run)
    assert acquisition._git_output(root, git_dir, "status") == "ok"
    arguments = captured["arguments"]
    environment = captured["env"]
    assert isinstance(arguments, list)
    assert isinstance(environment, dict)
    assert arguments[0] == acquisition._GIT_EXECUTABLE
    assert f"--git-dir={git_dir}" in arguments
    assert f"--work-tree={root}" in arguments
    assert "GIT_DIR" not in environment
    assert "GIT_WORK_TREE" not in environment
    assert "GIT_CONFIG_COUNT" not in environment
    assert environment["GIT_CONFIG_NOSYSTEM"] == "1"
    assert environment["GIT_OPTIONAL_LOCKS"] == "0"


def test_runtime_evidence_rejects_a_clean_but_unapproved_dependency_lock(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        (
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
            "--ignore-submodules=all",
        ): "",
        ("ls-files", "-v", "-z"): "H AGENTS.md\0",
        ("ls-files", "--stage", "-z"): REGULAR_GIT_STAGE,
        ("rev-parse", "HEAD"): "a" * 40,
    }
    monkeypatch.setattr(
        acquisition,
        "_validate_local_git_configuration",
        lambda _root: git_dir,
    )
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(
        acquisition,
        "_git_output",
        lambda _root, _git_dir, *arguments: outputs[arguments],
    )
    monkeypatch.setattr(
        acquisition,
        "safe_read_bytes",
        lambda *_args, **_kwargs: b"not-the-approved-lock",
    )
    monkeypatch.setattr(
        acquisition,
        "read_database_status",
        lambda *_args, **_kwargs: SimpleNamespace(
            is_current=True,
            current_version=1,
            latest_version=1,
        ),
    )

    with pytest.raises(SourceConfigurationError, match="dependency lock identity"):
        acquisition.collect_runtime_evidence(settings)


def test_runtime_evidence_value_objects_fail_closed() -> None:
    with pytest.raises(SourceConfigurationError, match="commit identity"):
        RuntimeEvidence(
            code_identity="not-a-commit",
            dependency_lock_sha256="A" * 64,
            warehouse_schema_version=1,
        )
    with pytest.raises(SourceConfigurationError, match="dependency-lock identity"):
        RuntimeEvidence(
            code_identity="a" * 40,
            dependency_lock_sha256="not-a-lock",
            warehouse_schema_version=1,
        )
    with pytest.raises(SourceConfigurationError, match="Migration 1"):
        RuntimeEvidence(
            code_identity="a" * 40,
            dependency_lock_sha256="A" * 64,
            warehouse_schema_version=2,  # type: ignore[arg-type]
        )


def test_clock_and_duplicate_payload_identity_validation_fail_closed(tmp_path: Path) -> None:
    with pytest.raises(SourceConfigurationError, match="aware datetime"):
        acquisition._now_utc(lambda: datetime(2026, 8, 30, 12, 0))

    target = tmp_path / "same.json"
    first = StoredPayload(target, "A" * 64, 1, True)
    duplicate = StoredPayload(target, "A" * 64, 1, False)
    assert acquisition._unique_payloads([first, duplicate]) == (first,)
    conflicting = StoredPayload(target, "B" * 64, 1, False)
    with pytest.raises(SourceResponseError, match="identity is inconsistent"):
        acquisition._unique_payloads([first, conflicting])


@pytest.mark.parametrize(
    "config_text, expected_message",
    [
        ("[include]\npath = ../outside\n", "helper or include"),
        ("[core]\nfsmonitor = hostile.exe\n", "path or helper redirection"),
    ],
)
def test_local_git_configuration_rejects_execution_and_path_redirection(
    tmp_path: Path,
    config_text: str,
    expected_message: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    git_dir = root / ".git"
    (git_dir / "objects/info").mkdir(parents=True)
    (git_dir / "config").write_text(config_text, encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match=expected_message):
        acquisition._validate_local_git_configuration(root)


def test_local_git_configuration_rejects_alternates_and_invalid_encoding(
    tmp_path: Path,
) -> None:
    alternates_root = create_governed_root(tmp_path / "alternates")
    alternates_git = alternates_root / ".git"
    (alternates_git / "objects/info").mkdir(parents=True)
    (alternates_git / "config").write_text(
        "[core]\nrepositoryformatversion = 0\n",
        encoding="utf-8",
    )
    (alternates_git / "objects/info/alternates").write_text(
        "outside\n",
        encoding="utf-8",
    )
    with pytest.raises(SourceConfigurationError, match="alternates"):
        acquisition._validate_local_git_configuration(alternates_root)

    encoding_root = create_governed_root(tmp_path / "encoding")
    encoding_git = encoding_root / ".git"
    (encoding_git / "objects/info").mkdir(parents=True)
    (encoding_git / "config").write_bytes(b"\xff")
    with pytest.raises(SourceConfigurationError, match="could not be verified"):
        acquisition._validate_local_git_configuration(encoding_root)

    safe_root = create_governed_root(tmp_path / "safe")
    safe_git = safe_root / ".git"
    (safe_git / "objects/info").mkdir(parents=True)
    (safe_git / "info").mkdir(exist_ok=True)
    (safe_git / "config").write_text(
        "[core]\nrepositoryformatversion = 0\nbare = false\n",
        encoding="utf-8",
    )
    (safe_git / "info/exclude").write_text("# comments only\n\n", encoding="utf-8")
    assert acquisition._validate_local_git_configuration(safe_root) == safe_git

    (safe_git / "info/exclude").write_text("hidden.py\n", encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match="exclude patterns"):
        acquisition._validate_local_git_configuration(safe_root)


def test_git_output_normalizes_process_and_command_failures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = tmp_path / "project"
    git_dir = root / ".git"

    def operating_system_failure(*_args: object, **_kwargs: object) -> object:
        raise OSError("synthetic process failure")

    monkeypatch.setattr(
        "mrie.sources.acquisition.subprocess.run",
        operating_system_failure,
    )
    with pytest.raises(SourceConfigurationError, match="could not be collected"):
        acquisition._git_output(root, git_dir, "status")

    def command_failure(
        arguments: list[str],
        **_kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(arguments, 1, stdout="", stderr="sensitive")

    monkeypatch.setattr("mrie.sources.acquisition.subprocess.run", command_failure)
    with pytest.raises(SourceConfigurationError, match="could not be collected") as raised:
        acquisition._git_output(root, git_dir, "status")
    assert "sensitive" not in str(raised.value)


def test_collect_runtime_evidence_accepts_only_the_exact_clean_state(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    lock_bytes = b"synthetic exact lock\n"
    lock_digest = hashlib.sha256(lock_bytes).hexdigest().upper()
    status_arguments = (
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    )
    outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        status_arguments: "",
        ("ls-files", "-v", "-z"): "H AGENTS.md\0",
        ("ls-files", "--stage", "-z"): REGULAR_GIT_STAGE,
        ("rev-parse", "HEAD"): "a" * 40,
    }
    monkeypatch.setattr(acquisition, "_CHECKPOINT3B_LOCK_SHA256", lock_digest)
    monkeypatch.setattr(acquisition, "_validate_local_git_configuration", lambda _root: git_dir)
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(
        acquisition,
        "_git_output",
        lambda _root, _git_dir, *arguments: outputs[arguments],
    )
    monkeypatch.setattr(acquisition, "safe_read_bytes", lambda *_args, **_kwargs: lock_bytes)
    monkeypatch.setattr(
        acquisition,
        "read_database_status",
        lambda *_args, **_kwargs: SimpleNamespace(
            is_current=True,
            current_version=1,
            latest_version=1,
        ),
    )

    evidence = acquisition.collect_runtime_evidence(settings)
    assert evidence.code_identity == "a" * 40
    assert evidence.dependency_lock_sha256 == lock_digest


@pytest.mark.skipif(os.name != "nt", reason="Windows-only retained Git inventory test")
def test_runtime_evidence_retains_git_configuration_across_git_commands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    (git_dir / "objects" / "info").mkdir(parents=True)
    (git_dir / "info").mkdir()
    config = git_dir / "config"
    config_bytes = b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    config.write_bytes(config_bytes)
    lock_bytes = b"synthetic exact lock\n"
    (root / "requirements.lock").write_bytes(lock_bytes)
    lock_digest = hashlib.sha256(lock_bytes).hexdigest().upper()
    status_arguments = (
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    )
    outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        status_arguments: "",
        ("ls-files", "-v", "-z"): "H AGENTS.md\0",
        ("ls-files", "--stage", "-z"): REGULAR_GIT_STAGE,
        ("rev-parse", "HEAD"): "a" * 40,
    }
    writer_attempted = False
    writer_denied = False
    writer_succeeded = False

    def guarded_git_output(_root: Path, _git_dir: Path, *arguments: str) -> str:
        nonlocal writer_attempted, writer_denied, writer_succeeded
        if not writer_attempted:
            writer_attempted = True
            original_stat = config.stat()
            try:
                with config.open("r+b") as writer:
                    writer.write(b"X" * len(config_bytes))
                    writer.flush()
                    os.utime(
                        config,
                        ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
                    )
                writer_succeeded = True
            except OSError:
                writer_denied = True
        return outputs[tuple(arguments)]

    monkeypatch.setattr(acquisition, "_CHECKPOINT3B_LOCK_SHA256", lock_digest)
    monkeypatch.setattr(acquisition, "_git_output", guarded_git_output)
    monkeypatch.setattr(
        acquisition,
        "read_database_status",
        lambda *_args, **_kwargs: SimpleNamespace(
            is_current=True,
            current_version=1,
            latest_version=1,
        ),
    )

    evidence = acquisition.collect_runtime_evidence(settings)

    assert evidence.code_identity == "a" * 40
    assert writer_attempted is True
    assert writer_denied is True
    assert writer_succeeded is False
    assert config.read_bytes() == config_bytes


def test_runtime_evidence_rejects_local_git_directory_identity(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(
        acquisition,
        "_validate_local_git_configuration",
        lambda _root: root / "outside/.git",
    )

    with pytest.raises(SourceConfigurationError, match="Git directory identity"):
        acquisition.collect_runtime_evidence(settings)


@pytest.mark.parametrize(
    "overrides, expected_message",
    [
        ({("rev-parse", "--show-toplevel"): "C:/outside"}, "worktree identity"),
        ({("rev-parse", "--absolute-git-dir"): "C:/outside/.git"}, "Git directory"),
        ({("rev-parse", "--is-inside-work-tree"): "false"}, "worktree identity"),
        ({("branch", "--show-current"): "feature"}, "main branch"),
        ({("remote",): "origin"}, "no Git remote"),
        (
            {
                (
                    "status",
                    "--porcelain=v1",
                    "--untracked-files=all",
                    "--ignore-submodules=all",
                ): " M source.py"
            },
            "clean committed implementation",
        ),
        (
            {("ls-files", "-v", "-z"): "S AGENTS.md\0"},
            "hidden tracked-file index flags",
        ),
        (
            {("ls-files", "-v", "-z"): "H README.md\0"},
            "inventories do not reconcile",
        ),
        (
            {("ls-files", "--stage", "-z"): f"160000 {'b' * 40} 0\tAGENTS.md\0"},
            "only regular tracked Git files",
        ),
        (
            {("ls-files", "--stage", "-z"): f"120000 {'b' * 40} 0\tAGENTS.md\0"},
            "only regular tracked Git files",
        ),
    ],
)
def test_collect_runtime_evidence_rejects_each_git_identity_gate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    overrides: dict[tuple[str, ...], str],
    expected_message: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    status_arguments = (
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    )
    outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        status_arguments: "",
        ("ls-files", "-v", "-z"): "H AGENTS.md\0",
        ("ls-files", "--stage", "-z"): REGULAR_GIT_STAGE,
        ("rev-parse", "HEAD"): "a" * 40,
    }
    outputs.update(overrides)
    monkeypatch.setattr(acquisition, "_validate_local_git_configuration", lambda _root: git_dir)
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(
        acquisition,
        "_git_output",
        lambda _root, _git_dir, *arguments: outputs[arguments],
    )

    with pytest.raises(SourceConfigurationError, match=expected_message):
        acquisition.collect_runtime_evidence(settings)


def test_gitlink_mode_is_rejected_before_status_can_traverse_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    status_arguments = (
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    )
    outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        ("ls-files", "--stage", "-z"): f"160000 {'b' * 40} 0\texternal\0",
    }
    calls: list[tuple[str, ...]] = []

    def guarded_git_output(_root: Path, _git_dir: Path, *arguments: str) -> str:
        key = tuple(arguments)
        calls.append(key)
        if key == status_arguments:
            pytest.fail("status must not run before a gitlink is rejected")
        return outputs[key]

    monkeypatch.setattr(acquisition, "_validate_local_git_configuration", lambda _root: git_dir)
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(acquisition, "_git_output", guarded_git_output)

    with pytest.raises(SourceConfigurationError, match="only regular tracked Git files"):
        acquisition.collect_runtime_evidence(settings)
    assert status_arguments not in calls


def test_collect_runtime_evidence_rejects_schema_and_final_state_changes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    git_dir = root / ".git"
    status_arguments = (
        "status",
        "--porcelain=v1",
        "--untracked-files=all",
        "--ignore-submodules=all",
    )
    base_outputs = {
        ("rev-parse", "--show-toplevel"): str(root),
        ("rev-parse", "--absolute-git-dir"): str(git_dir),
        ("rev-parse", "--is-inside-work-tree"): "true",
        ("branch", "--show-current"): "main",
        ("remote",): "",
        status_arguments: "",
        ("ls-files", "-v", "-z"): "H AGENTS.md\0",
        ("ls-files", "--stage", "-z"): REGULAR_GIT_STAGE,
        ("rev-parse", "HEAD"): "a" * 40,
    }
    monkeypatch.setattr(acquisition, "_validate_local_git_configuration", lambda _root: git_dir)
    _disable_runtime_directory_guards(monkeypatch)
    monkeypatch.setattr(acquisition, "safe_read_bytes", lambda *_args, **_kwargs: b"lock")

    monkeypatch.setattr(
        acquisition,
        "_git_output",
        lambda _root, _git_dir, *arguments: base_outputs[arguments],
    )
    monkeypatch.setattr(
        acquisition,
        "read_database_status",
        lambda *_args, **_kwargs: SimpleNamespace(
            is_current=False,
            current_version=0,
            latest_version=1,
        ),
    )
    with pytest.raises(SourceConfigurationError, match="Migration 1"):
        acquisition.collect_runtime_evidence(settings)

    calls = {("rev-parse", "HEAD"): 0, status_arguments: 0}

    def changing_output(_root: Path, _git_dir: Path, *arguments: str) -> str:
        key = tuple(arguments)
        if key in calls:
            calls[key] += 1
        if key == ("rev-parse", "HEAD") and calls[key] == 2:
            return "b" * 40
        return base_outputs[key]

    monkeypatch.setattr(acquisition, "_git_output", changing_output)
    monkeypatch.setattr(
        acquisition,
        "read_database_status",
        lambda *_args, **_kwargs: SimpleNamespace(
            is_current=True,
            current_version=1,
            latest_version=1,
        ),
    )
    with pytest.raises(SourceConfigurationError, match="changed during runtime"):
        acquisition.collect_runtime_evidence(settings)


def test_backfill_window_rejects_bad_types_gate_time_and_calendar(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    with pytest.raises(SourceConfigurationError, match="exact calendar date"):
        build_backfill_window(
            settings,
            datetime(2026, 8, 28, tzinfo=UTC),
            now=NOW,
        )
    with pytest.raises(SourceConfigurationError, match="timezone-aware"):
        build_backfill_window(settings, CUTOFF, now=datetime(2026, 8, 30, 12, 0))
    with pytest.raises(SourceAccessNotAuthorizedError, match="has not passed"):
        build_backfill_window(
            settings,
            CUTOFF,
            now=datetime(2026, 8, 29, 0, 59, tzinfo=UTC),
        )
    with pytest.raises(SourceConfigurationError, match="not an XNYS session"):
        build_backfill_window(settings, date(2026, 8, 29), now=NOW)

    valid = build_backfill_window(settings, CUTOFF, now=NOW)
    monkeypatch.setattr(acquisition, "xnys_sessions", lambda *_args: valid.sessions[1:])
    with pytest.raises(SourceConfigurationError, match="too few"):
        build_backfill_window(settings, CUTOFF, now=NOW)

    invalid_clock = settings.model_copy(
        update={"source": settings.source.model_copy(update={"cutoff_time": "invalid"})}
    )
    with pytest.raises(SourceConfigurationError, match="cutoff configuration"):
        build_backfill_window(invalid_clock, CUTOFF, now=NOW)


def test_live_settings_gate_rejects_every_runtime_escape(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    offline = load_settings(root=root, environment={}, expected_root=None)
    live = offline.model_copy(
        update={"source": offline.source.model_copy(update={"network_enabled": True})}
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="live permit"):
        acquisition._validate_live_settings(offline)

    credentialed = live.model_copy(
        update={"source": live.source.model_copy(update={"credential_env_var": "YAHOO_TOKEN"})}
    )
    with pytest.raises(SourceAccessNotAuthorizedError, match="credentials"):
        acquisition._validate_live_settings(credentialed)

    wrong_host = live.model_copy(
        update={"source": live.source.model_copy(update={"allowed_hosts": ("example.com",)})}
    )
    with pytest.raises(SourceConfigurationError, match="endpoint boundary"):
        acquisition._validate_live_settings(wrong_host)

    paginated = live.model_copy(update={"source": live.source.model_copy(update={"max_pages": 2})})
    with pytest.raises(SourceConfigurationError, match="unpaginated"):
        acquisition._validate_live_settings(paginated)

    monkeypatch.setattr(acquisition, "load_settings", lambda **_kwargs: live)
    with pytest.raises(SourceAccessNotAuthorizedError, match="network-disabled"):
        acquisition._validate_live_settings(live)


def test_chart_receipt_validation_rejects_malformed_and_noncanonical_evidence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = HistoryRequest(symbol="SPY", start=date(2026, 8, 27), end=date(2026, 8, 29))
    payload = b"{}"
    receipt = FakeReceipt(
        symbol="SPY",
        safe_url="https://query2.finance.yahoo.com/v8/finance/chart/SPY",
        payload=payload,
        content_type="application/json",
        content_sha256=hashlib.sha256(payload).hexdigest().upper(),
        byte_count=len(payload),
        retrieval_started_at=NOW,
        retrieval_time=NOW,
    )
    assert acquisition._validate_receipt(receipt, request) is receipt
    assert acquisition._validate_receipt(replace(receipt, content_type=""), request)

    with pytest.raises(SourceResponseError, match="receipt is invalid"):
        acquisition._validate_receipt(SimpleNamespace(), request)
    invalid_receipts = (
        replace(receipt, symbol="QQQ"),
        replace(receipt, payload=bytearray(payload)),  # type: ignore[arg-type]
        replace(receipt, content_type=" application/json"),
        replace(receipt, content_sha256="A" * 64),
        replace(receipt, byte_count=999),
        replace(receipt, retrieval_started_at=datetime(2026, 8, 30, 12, 0)),
        replace(receipt, retrieval_time=NOW - timedelta(seconds=1)),
    )
    for invalid in invalid_receipts:
        with pytest.raises(SourceResponseError, match="receipt is invalid"):
            acquisition._validate_receipt(invalid, request)

    with pytest.raises((SourceRequestError, SourceResponseError)):
        acquisition._validate_receipt(
            replace(
                receipt,
                safe_url=("https://query2.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret"),
            ),
            request,
        )
    with pytest.raises((SourceRequestError, SourceResponseError)):
        acquisition._validate_receipt(
            replace(
                receipt,
                safe_url="https://query1.finance.yahoo.com/v8/finance/chart/SPY",
            ),
            request,
        )
    with monkeypatch.context() as identity_patch:
        identity_patch.setattr(
            acquisition,
            "safe_request_identity",
            lambda value, **_kwargs: value,
        )
        with pytest.raises(SourceResponseError, match="does not match its request manifest"):
            acquisition._validate_receipt(
                replace(
                    receipt,
                    safe_url="https://query2.finance.yahoo.com/v8/finance/chart/QQQ",
                ),
                request,
            )


def test_aligned_page_validation_rejects_partial_oversized_and_mismatched_pages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    settings = load_settings(root=root, environment={}, expected_root=None)
    request = HistoryRequest(symbol="SPY", start=date(2026, 8, 27), end=date(2026, 8, 29))
    payload = _aligned_payload("SPY", (date(2026, 8, 27), date(2026, 8, 28)))
    safe_url = "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
    page = ProviderPage(
        cursor=None,
        next_cursor=None,
        payload=payload,
        content_type="application/json",
        request_identity=safe_url,
        final_url=safe_url,
        retrieval_started_at=NOW,
        retrieval_time=NOW,
        complete=True,
    )
    result = acquisition._validate_aligned_page(settings, request, page)
    assert result.parsed.symbol == "SPY"

    with pytest.raises(SourceResponseError, match="page is invalid"):
        acquisition._validate_aligned_page(
            settings,
            request,
            SimpleNamespace(),  # type: ignore[arg-type]
        )
    for invalid in (
        page.model_copy(update={"complete": False}),
        page.model_copy(update={"cursor": "unexpected"}),
        page.model_copy(update={"content_type": "text/plain"}),
    ):
        with pytest.raises(SourceResponseError, match="incomplete or unapproved"):
            acquisition._validate_aligned_page(settings, request, invalid)

    tiny = settings.model_copy(
        update={"source": settings.source.model_copy(update={"max_response_bytes": 1_024})}
    )
    oversized = page.model_copy(update={"payload": payload + b" " * 2_000})
    with pytest.raises(SourceResponseError, match="incomplete or unapproved"):
        acquisition._validate_aligned_page(tiny, request, oversized)

    mismatched = page.model_copy(
        update={"final_url": "https://query1.finance.yahoo.com/v8/finance/chart/SPY"}
    )
    with pytest.raises(SourceResponseError, match="approved endpoint boundary"):
        acquisition._validate_aligned_page(settings, request, mismatched)

    malformed = page.model_copy(update={"payload": b"not-json"})
    with pytest.raises(SourceResponseError):
        acquisition._validate_aligned_page(settings, request, malformed)

    with monkeypatch.context() as identity_patch:
        identity_patch.setattr(
            acquisition,
            "safe_request_identity",
            lambda value, **_kwargs: value,
        )
        mismatched_identities = page.model_copy(
            update={"final_url": "https://query1.finance.yahoo.com/v8/finance/chart/SPY"}
        )
        with pytest.raises(SourceResponseError, match="identities disagree"):
            acquisition._validate_aligned_page(settings, request, mismatched_identities)


def test_invalid_raw_attempts_reject_duplicate_and_inconsistent_identities(
    tmp_path: Path,
) -> None:
    payload = b"{}"
    digest = hashlib.sha256(payload).hexdigest().upper()
    receipt = FakeReceipt(
        symbol="SPY",
        safe_url="https://query2.finance.yahoo.com/v8/finance/chart/SPY",
        payload=payload,
        content_type="application/json",
        content_sha256=digest,
        byte_count=len(payload),
        retrieval_started_at=NOW,
        retrieval_time=NOW,
    )
    attempt = acquisition._RawAttempt(
        attempt_number=1,
        receipt=receipt,
        stored_raw=StoredPayload(
            path=tmp_path / "synthetic.json",
            content_sha256=digest,
            byte_count=len(payload),
            created=True,
        ),
        manifest_created_at=NOW,
    )
    expected = PublishedManifest(
        kind="source",
        manifest_id="source-run-spy-attempt-1-invalid",
        path=tmp_path / "source.json",
        content_sha256="A" * 64,
        byte_count=1,
        created=True,
    )
    unused_store = cast(
        ImmutableManifestStore,
        SimpleNamespace(publish=lambda _model: pytest.fail("publish must not be called")),
    )

    with pytest.raises(SourceResponseError, match="identity is duplicated"):
        acquisition._publish_invalid_raw_attempts(
            unused_store,
            run_id="run",
            symbol="SPY",
            request_manifest_id="request-run-spy",
            raw_attempts=[attempt, attempt],
            published_by_attempt={1: expected},
        )

    with pytest.raises(SourceResponseError, match="identity is inconsistent"):
        acquisition._publish_invalid_raw_attempts(
            unused_store,
            run_id="run",
            symbol="SPY",
            request_manifest_id="request-run-spy",
            raw_attempts=[attempt],
            published_by_attempt={1: replace(expected, manifest_id="source-wrong")},
        )


def test_source_attempt_identity_bounds_fail_closed() -> None:
    request = HistoryRequest(symbol="SPY", start=date(2026, 8, 27), end=date(2026, 8, 29))
    payload = b"{}"
    receipt = FakeReceipt(
        symbol="SPY",
        safe_url="https://query2.finance.yahoo.com/v8/finance/chart/SPY",
        payload=payload,
        content_type="application/json",
        content_sha256=hashlib.sha256(payload).hexdigest().upper(),
        byte_count=len(payload),
        retrieval_started_at=NOW,
        retrieval_time=NOW,
    )
    for attempt in (0, 6):
        with pytest.raises(SourceResponseError, match="attempt identity"):
            acquisition._source_manifest(
                run_id="run",
                symbol=request.symbol,
                request_manifest_id="request-run-spy",
                receipt=receipt,
                attempt_number=attempt,
                status=SourceManifestStatus.INVALID,
                record_count=None,
                coverage_start=None,
                coverage_end=None,
                created_at=NOW,
            )
        with pytest.raises(SourceResponseError, match="attempt identity"):
            acquisition._failed_source_manifest(
                run_id="run",
                symbol=request.symbol,
                request_manifest_id="request-run-spy",
                attempt_number=attempt,
                retrieval_started_at=NOW,
                retrieval_time=NOW,
            )
