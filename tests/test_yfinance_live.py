"""Network-free adversarial tests for the governed live yfinance boundary."""

from __future__ import annotations

import builtins
import hashlib
import json
import math
import traceback
from collections.abc import Callable, Iterator
from dataclasses import FrozenInstanceError, dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Never, cast
from zoneinfo import ZoneInfo

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.errors import (
    ImmutableWriteError,
    SourceConfigurationError,
    SourcePaginationError,
    SourceRequestError,
    SourceResponseError,
    SourceSchemaError,
)
from mrie.sources import yfinance_live as live_module
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    AdapterOutcome,
    EgressDisposition,
    ImmutableAttemptLedger,
    endpoint_identity_for,
)
from mrie.sources.models import HistoryRequest, SourceClientMode
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.sources.yfinance_live import (
    GovernedEgressBlockedError,
    GovernedYahooSession,
    LiveYFinanceClientConfig,
    YFinanceLiveClient,
)
from tests.support import create_governed_root

EASTERN = ZoneInfo("America/New_York")
STARTED = datetime(2026, 8, 30, 14, 0, tzinfo=UTC)
COMPLETED = datetime(2026, 8, 30, 14, 1, tzinfo=UTC)


@dataclass(slots=True)
class FakeResponse:
    """Minimum curl response surface consumed by the governed session."""

    url: str = "https://query2.finance.yahoo.com/v8/finance/chart/SPY?secret=redacted"
    status_code: int = 200
    headers: object = None
    content: object = b'{"chart":{}}'
    chunks: tuple[bytes, ...] | None = None

    def __post_init__(self) -> None:
        if self.headers is None:
            self.headers = {"Content-Type": "application/json; charset=utf-8"}

    @property
    def text(self) -> str:
        if type(self.content) is not bytes:
            raise TypeError("synthetic response content is not bytes")
        return self.content.decode("utf-8")

    def json(self) -> object:
        return json.loads(self.text)


class FailingReturnedResponse:
    """Returned transport object with one adversarial post-return surface."""

    def __init__(self, failure_surface: str) -> None:
        self._failure_surface = failure_surface
        self._content = b"transport-owned-content"

    @property
    def content(self) -> bytes:
        return self._content

    @content.setter
    def content(self, value: bytes) -> None:
        if self._failure_surface == "content":
            raise RuntimeError("synthetic content setter failure")
        self._content = value

    @property
    def status_code(self) -> int:
        if self._failure_surface == "status":
            raise RuntimeError("synthetic status accessor failure")
        return 200

    @property
    def url(self) -> str:
        if self._failure_surface == "url-accessor":
            raise RuntimeError("synthetic URL accessor failure")
        if self._failure_surface == "invalid-url":
            return "https://evil.example/v8/finance/chart/XLK"
        return "https://query2.finance.yahoo.com/v8/finance/chart/XLK?ignored=true"

    @property
    def headers(self) -> dict[str, str]:
        if self._failure_surface == "headers":
            raise RuntimeError("synthetic headers accessor failure")
        return {"Content-Type": "application/json"}


class FakeMonotonic:
    """Deterministic monotonic clock advanced only by explicit test code."""

    def __init__(self, value: float = 0.0) -> None:
        self.value = value

    def __call__(self) -> float:
        return self.value


@pytest.fixture
def history_request() -> HistoryRequest:
    return HistoryRequest(symbol="SPY", start=date(2026, 8, 26), end=date(2026, 8, 29))


@pytest.fixture
def live_config(tmp_path: Path) -> LiveYFinanceClientConfig:
    root = create_governed_root(tmp_path / "project")
    return LiveYFinanceClientConfig(root=root, cache_path=root / "data/private/yfinance-cache")


def _history_params(request: HistoryRequest) -> dict[str, object]:
    return {
        "period1": int(
            datetime.combine(request.start, datetime.min.time(), tzinfo=EASTERN).timestamp()
        ),
        "period2": int(
            datetime.combine(request.end, datetime.min.time(), tzinfo=EASTERN).timestamp()
        ),
        "interval": "1d",
        "includePrePost": False,
        "events": "div,splits,capitalGains",
    }


def _frame(*, volume: object = 100, extra_column: bool = False) -> pd.DataFrame:
    values: dict[str, list[object]] = {
        "Open": [10.0, 11.0],
        "High": [12.0, 13.0],
        "Low": [9.0, 10.0],
        "Close": [11.0, 12.0],
        "Adj Close": [10.5, 11.5],
        "Volume": [volume, 200],
        "Dividends": [0.0, 0.25],
        "Stock Splits": [0.0, 0.0],
        "Capital Gains": [0.0, 0.0],
    }
    if extra_column:
        values["Unexpected"] = [1, 2]
    return pd.DataFrame(
        values,
        index=pd.DatetimeIndex(
            ["2026-08-27 00:00:00-04:00", "2026-08-28 00:00:00-04:00"],
            name="Date",
        ),
    )


def _real_yfinance_chart_payload(symbol: str) -> bytes:
    timestamps = [
        int(datetime(2026, 8, 27, 13, 30, tzinfo=UTC).timestamp()),
        int(datetime(2026, 8, 28, 13, 30, tzinfo=UTC).timestamp()),
    ]
    document = {
        "chart": {
            "result": [
                {
                    "meta": {
                        "symbol": symbol,
                        "currency": "USD",
                        "instrumentType": "ETF",
                        "exchangeTimezoneName": "America/New_York",
                        "dataGranularity": "1d",
                    },
                    "timestamp": timestamps,
                    "indicators": {
                        "quote": [
                            {
                                "open": [10.0, 11.0],
                                "high": [12.0, 13.0],
                                "low": [9.0, 10.0],
                                "close": [11.0, 12.0],
                                "volume": [100, 200],
                            }
                        ],
                        "adjclose": [{"adjclose": [10.5, 11.5]}],
                    },
                    "events": {
                        "dividends": {
                            str(timestamps[1]): {
                                "amount": 0.25,
                                "date": timestamps[1],
                            }
                        }
                    },
                }
            ],
            "error": None,
        }
    }
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _patch_transport(
    monkeypatch: pytest.MonkeyPatch,
    response_factory: Callable[[], FakeResponse] = FakeResponse,
) -> list[dict[str, object]]:
    calls: list[dict[str, object]] = []

    def fake_request(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> object:
        calls.append({"method": method, "url": url, **kwargs})
        response = response_factory()
        callback = kwargs.get("content_callback")
        if not callable(callback):
            raise AssertionError("governed transport omitted its bounded callback")
        chunks: tuple[object, ...]
        if response.chunks is None:
            chunks = (response.content,)
        else:
            chunks = cast(tuple[object, ...], response.chunks)
        for chunk in chunks:
            accepted = callback(chunk)
            if type(chunk) is not bytes or accepted != len(chunk):
                raise OSError("synthetic bounded-write abort")
        response.content = b""
        return response

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        fake_request,
    )
    return calls


def _bound_session(
    config: LiveYFinanceClientConfig,
    request: HistoryRequest,
    *,
    utc_now: Callable[[], datetime] = lambda: STARTED,
    monotonic: Callable[[], float] = lambda: 0.0,
    sleep: Callable[[float], None] = lambda _seconds: None,
) -> GovernedYahooSession:
    ledger, adapter_reservation = _ledger_and_reservation(config, request)
    session = GovernedYahooSession(
        config,
        attempt_ledger=ledger,
        utc_now=utc_now,
        monotonic=monotonic,
        sleep=sleep,
    )
    session.bind_request(request, adapter_reservation)
    return session


def _ledger_and_reservation(
    config: LiveYFinanceClientConfig,
    request: HistoryRequest,
) -> tuple[ImmutableAttemptLedger, AdapterAttemptReservation]:
    ledger = ImmutableAttemptLedger(
        config.root,
        config.root / "data/evidence/synthetic-incremental-attempts",
        run_id="synthetic-yfinance-egress",
        plan_sha256="A" * 64,
    )
    target_ordinal = CORE_UNIVERSE_SYMBOLS.index(request.symbol) + 1
    for logical_request_ordinal, prior_symbol in enumerate(
        CORE_UNIVERSE_SYMBOLS[: target_ordinal - 1],
        start=1,
    ):
        prior_adapter = ledger.reserve_adapter(
            symbol=prior_symbol,
            logical_request_ordinal=logical_request_ordinal,
            endpoint_identity=endpoint_identity_for(prior_symbol),
            started_at=STARTED,
        )
        prior_egress = ledger.reserve_egress(
            prior_adapter,
            endpoint_identity_for(prior_symbol),
            STARTED,
        )
        ledger.record_egress_disposition(
            prior_egress,
            EgressDisposition.CONTACTED,
            recorded_at=STARTED,
        )
        ledger.record_adapter_outcome(
            prior_adapter,
            AdapterOutcome.SUCCEEDED,
            detail_code="SYNTHETIC_PRIOR_COMPLETE",
            recorded_at=STARTED,
        )
    reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=target_ordinal,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=STARTED,
    )
    return ledger, reservation


def _governed_client(
    config: LiveYFinanceClientConfig,
    request: HistoryRequest,
    *,
    utc_now: Callable[[], datetime] = lambda: STARTED,
    monotonic: Callable[[], float] = lambda: 0.0,
    sleep: Callable[[float], None] = lambda _seconds: None,
) -> tuple[YFinanceLiveClient, AdapterAttemptReservation]:
    ledger, adapter_reservation = _ledger_and_reservation(config, request)
    client = YFinanceLiveClient(
        config,
        attempt_ledger=ledger,
        utc_now=utc_now,
        monotonic=monotonic,
        sleep=sleep,
    )
    return client, adapter_reservation


def _rebind_session_for_retry(
    session: GovernedYahooSession,
    request: HistoryRequest,
) -> None:
    ledger = session._attempt_ledger
    adapter_reservation = session._adapter_reservation
    if ledger is None or adapter_reservation is None:
        raise AssertionError("synthetic governed session lost its ledger reservation")
    ledger.record_adapter_outcome(
        adapter_reservation,
        AdapterOutcome.RETRYABLE_FAILURE,
        detail_code="SYNTHETIC_OUTER_RETRY",
        recorded_at=STARTED,
    )
    session.release_request()
    retry_reservation = ledger.reserve_adapter(
        symbol=request.symbol,
        logical_request_ordinal=CORE_UNIVERSE_SYMBOLS.index(request.symbol) + 1,
        endpoint_identity=endpoint_identity_for(request.symbol),
        started_at=STARTED,
    )
    session.bind_request(request, retry_reservation)


def _first_incremental_request(request: HistoryRequest) -> HistoryRequest:
    return HistoryRequest(
        symbol="XLK",
        start=request.start,
        end=request.end,
    )


def test_rate_limiter_rejects_nonfinite_initial_and_post_sleep_clocks() -> None:
    initial = live_module._RequestRateLimiter(
        6,
        monotonic=lambda: math.nan,
        sleep=lambda _seconds: None,
    )
    with pytest.raises(SourceRequestError, match="clock is invalid"):
        initial.wait()

    moments: Iterator[float] = iter([0.0, 0.0, math.inf])
    delayed = live_module._RequestRateLimiter(
        6,
        monotonic=lambda: next(moments),
        sleep=lambda _seconds: None,
    )
    delayed.wait()
    with pytest.raises(SourceRequestError, match="clock is invalid"):
        delayed.wait()


def test_chart_url_rejects_invalid_port_during_fail_closed_parsing() -> None:
    with pytest.raises(GovernedEgressBlockedError):
        live_module._validate_chart_url(
            "https://query2.finance.yahoo.com:not-a-port/v8/finance/chart/SPY",
            "SPY",
            response_url=False,
        )

    with pytest.raises(GovernedEgressBlockedError):
        live_module._validate_chart_url(
            "https://query1.finance.yahoo.com/v8/finance/chart/SPY",
            "SPY",
            response_url=False,
        )


def test_governed_session_forces_transport_controls_and_paces_actual_requests(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_transport(monkeypatch)
    monotonic = FakeMonotonic()
    delays: list[float] = []
    session = _bound_session(
        live_config,
        history_request,
        monotonic=monotonic,
        sleep=delays.append,
    )
    try:
        for attempt in range(2):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
                allow_redirects=True,
            )
            assert session.take_history_response() is not None
            if attempt == 0:
                _rebind_session_for_retry(session, history_request)
    finally:
        session.release_request()
        session.close()

    assert len(calls) == 2
    assert delays == [10.0]
    assert cast(object, session.verify) == live_module._LOCKED_CA_BUNDLE
    assert session.last_safe_url == "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
    for call in calls:
        assert call["method"] == "GET"
        assert call["allow_redirects"] is False
        assert call["max_redirects"] == 0
        assert call["verify"] == live_module._LOCKED_CA_BUNDLE
        assert call["proxy"] is None
        assert call["proxies"] == {}
        assert call["stream"] is False
        assert call["accept_encoding"] == "gzip, deflate, br"
        assert call["discard_cookies"] is False
        assert callable(call["content_callback"])


def test_ledger_bound_session_reserves_before_transport_and_records_contact(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    transport_observations: list[str] = []

    def fake_request(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> FakeResponse:
        reservation_path = ledger.base_path / "egress/reservations/000001.json"
        assert reservation_path.is_file()
        transport_observations.append(f"{method}:{url}")
        response = FakeResponse(url=f"{endpoint_identity_for(request.symbol)}?secret=redacted")
        callback = kwargs["content_callback"]
        assert callable(callback)
        assert callback(response.content) == len(cast(bytes, response.content))
        response.content = b""
        return response

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        fake_request,
    )
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        session.get(
            endpoint_identity_for(request.symbol),
            params=_history_params(request),
            timeout=10.0,
        )
    finally:
        session.release_request()
        session.close()

    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert transport_observations == ["GET:https://query2.finance.yahoo.com/v8/finance/chart/XLK"]
    assert summary.summary.egress_reservation_count == 1
    assert summary.summary.contacted_count == 1
    assert summary.summary.contact_possible_count == 0
    assert summary.summary.authority_consumed is True


def test_ledger_bound_session_fails_closed_when_contact_disposition_cannot_persist(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    calls = _patch_transport(monkeypatch)

    def fail_disposition(*_args: object, **_kwargs: object) -> None:
        raise ImmutableWriteError("synthetic disposition persistence failure")

    monkeypatch.setattr(ledger, "record_egress_disposition", fail_disposition)
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(ImmutableWriteError, match="disposition persistence"):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()

    assert len(calls) == 1
    assert (ledger.base_path / "egress/reservations/000001.json").is_file()
    assert not tuple((ledger.base_path / "egress/dispositions").iterdir())


def test_ledger_bound_session_fails_before_transport_when_reservation_fails(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    calls = _patch_transport(monkeypatch)

    def fail_reservation(*_args: object, **_kwargs: object) -> None:
        raise ImmutableWriteError("synthetic durable reservation failure")

    monkeypatch.setattr(ledger, "reserve_egress", fail_reservation)
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(ImmutableWriteError, match="synthetic durable"):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()

    assert calls == []
    assert not any((ledger.base_path / "egress/reservations").iterdir())


def test_ledger_bound_session_records_contact_possible_when_transport_raises(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)

    def fail_transport(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> Never:
        del method, url, kwargs
        assert (ledger.base_path / "egress/reservations/000001.json").is_file()
        raise OSError("synthetic transport failure")

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        fail_transport,
    )
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(OSError, match="synthetic transport"):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()

    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert summary.summary.egress_reservation_count == 1
    assert summary.summary.contacted_count == 0
    assert summary.summary.contact_possible_count == 1
    assert summary.summary.authority_consumed is True


def test_ledger_bound_session_records_contact_possible_when_transport_is_cancelled(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)

    def cancel_transport(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> Never:
        del method, url, kwargs
        raise KeyboardInterrupt("synthetic transport cancellation")

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        cancel_transport,
    )
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(KeyboardInterrupt, match="transport cancellation"):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()

    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert summary.summary.contacted_count == 0
    assert summary.summary.contact_possible_count == 1
    assert summary.summary.authority_consumed is True


def test_ledger_bound_session_rejects_incomplete_or_mismatched_binding(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    legacy = GovernedYahooSession(live_config)
    governed = GovernedYahooSession(live_config, attempt_ledger=ledger)
    wrong_request = HistoryRequest(
        symbol="SPY",
        start=history_request.start,
        end=history_request.end,
    )
    try:
        with pytest.raises(SourceRequestError, match="binding is incomplete"):
            legacy.bind_request(request, adapter_reservation)
        with pytest.raises(SourceRequestError, match="binding is incomplete"):
            governed.bind_request(request)
        with pytest.raises(SourceRequestError, match="does not match"):
            governed.bind_request(wrong_request, adapter_reservation)
    finally:
        legacy.close()
        governed.close()


def test_unledgered_client_and_session_refuse_before_native_transport(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transport_calls: list[bool] = []
    ticker_calls: list[bool] = []
    invalid_ledger = cast(ImmutableAttemptLedger, object())

    def forbidden_transport(*_args: object, **_kwargs: object) -> Never:
        transport_calls.append(True)
        raise AssertionError("native transport must not run without durable reservations")

    class ForbiddenTicker:
        def __init__(self, *_args: object, **_kwargs: object) -> None:
            ticker_calls.append(True)
            raise AssertionError("direct fetch must refuse before ticker construction")

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        forbidden_transport,
    )

    with pytest.raises(SourceConfigurationError, match="attempt-ledger identity"):
        GovernedYahooSession(live_config, attempt_ledger=invalid_ledger)
    with pytest.raises(SourceConfigurationError, match="attempt-ledger identity"):
        YFinanceLiveClient(live_config, attempt_ledger=invalid_ledger)

    session = GovernedYahooSession(live_config)
    session.bind_request(history_request)
    try:
        with pytest.raises(
            GovernedEgressBlockedError,
            match="attempt ledger and durable adapter reservation",
        ):
            session.get(
                endpoint_identity_for(history_request.symbol),
                params=_history_params(history_request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()

    monkeypatch.setattr(live_module.yf, "Ticker", ForbiddenTicker)  # type: ignore[attr-defined]
    client = YFinanceLiveClient(live_config)
    try:
        with pytest.raises(SourceRequestError, match="requires fetch_governed"):
            client.fetch(history_request)
    finally:
        client.close()

    assert transport_calls == []
    assert ticker_calls == []


def test_session_rejects_ancillary_range_egress_and_captures_only_exact_period_response(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    history_payload = b'{"chart": {"kind": "history", "spacing": true}}\n'
    calls = _patch_transport(monkeypatch, lambda: FakeResponse(content=history_payload))
    session = _bound_session(live_config, history_request)
    try:
        with pytest.raises(GovernedEgressBlockedError):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params={"range": "1d", "interval": "1d"},
                timeout=10.0,
            )
        assert calls == []
        session.get(
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            params=_history_params(history_request),
            timeout=10.0,
        )
        captured = session.take_history_response()
        assert captured is not None
        assert captured.payload == history_payload
        assert captured.safe_url == "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
        assert captured.content_type == "application/json"
        assert captured.status_code == 200
        assert captured.failure_kind is None
        assert captured.retry_after_seconds is None
        assert session.take_history_response() is None
    finally:
        session.release_request()
        session.close()
    assert len(calls) == 1


def test_session_blocks_provider_second_period_attempt_before_egress_until_rebound(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    responses: Iterator[FakeResponse] = iter(
        [
            FakeResponse(status_code=429, content=b"first bounded failure"),
            FakeResponse(content=b"outer governed retry"),
        ]
    )
    calls = _patch_transport(monkeypatch, lambda: next(responses))
    monotonic = FakeMonotonic()
    delays: list[float] = []
    session = _bound_session(
        live_config,
        history_request,
        monotonic=monotonic,
        sleep=delays.append,
    )
    try:
        with pytest.raises(ProviderRequestFailure):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
        first = session.take_history_response()
        assert first is not None
        assert first.payload == b"first bounded failure"

        with pytest.raises(GovernedEgressBlockedError, match="Only one"):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
        assert len(calls) == 1
        assert delays == []

        _rebind_session_for_retry(session, history_request)
        session.get(
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            params=_history_params(history_request),
            timeout=10.0,
        )
        rebound = session.take_history_response()
        assert rebound is not None
        assert rebound.payload == b"outer governed retry"
    finally:
        session.release_request()
        session.close()
    assert len(calls) == 2
    assert delays == [10.0]


def test_session_streams_decompressed_chunks_into_a_bounded_compatible_content_buffer(
    tmp_path: Path,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    config = LiveYFinanceClientConfig(
        root=root,
        cache_path=root / "data/private/cache",
        max_response_bytes=1024,
    )
    chunks = (b"a" * 600, b"b" * 424)
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(content=b"transport-buffer-must-not-win", chunks=chunks),
    )
    session = _bound_session(config, history_request)
    try:
        response = session.get(
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            params=_history_params(history_request),
            timeout=10.0,
        )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert response.content == b"".join(chunks)
    assert captured is not None
    assert captured.payload == response.content


def test_session_aborts_incrementally_before_decompressed_body_exceeds_bound(
    tmp_path: Path,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    config = LiveYFinanceClientConfig(
        root=root,
        cache_path=root / "data/private/cache",
        max_response_bytes=1024,
    )
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(content=b"unused", chunks=(b"a" * 700, b"b" * 400)),
    )
    session = _bound_session(config, history_request)
    try:
        with pytest.raises(SourceResponseError, match="byte boundary"):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == b"a" * 700 + b"b" * 324
    assert captured.body_truncated is True
    assert captured.content_type == ""
    assert captured.status_code is None
    assert captured.failure_kind is ProviderFailureKind.MALFORMED


@pytest.mark.parametrize(
    ("failure_surface", "error"),
    (
        ("content", SourceResponseError),
        ("status", SourceResponseError),
        ("url-accessor", SourceResponseError),
        ("invalid-url", GovernedEgressBlockedError),
        ("headers", SourceResponseError),
    ),
)
def test_returned_response_is_captured_before_any_post_return_surface_can_fail(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    failure_surface: str,
    error: type[Exception],
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    payload = b"partial-or-complete bytes retained before response inspection"

    def returned_response(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> object:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(payload) == len(payload)
        return FailingReturnedResponse(failure_surface)

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        returned_response,
    )
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(error):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()

    assert captured is not None
    assert captured.payload == payload
    assert captured.safe_url == endpoint_identity_for(request.symbol)
    assert captured.content_type == ""
    assert captured.status_code is None
    assert captured.failure_kind is ProviderFailureKind.MALFORMED
    assert captured.retry_after_seconds is None
    assert captured.body_truncated is False
    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert summary.summary.contacted_count == 1
    assert summary.summary.contact_possible_count == 0


def test_partial_body_timeout_is_captured_before_contacted_failure_propagates(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    prefix = b"bounded prefix received before timeout"

    def timeout_after_prefix(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> Never:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(prefix) == len(prefix)
        raise TimeoutError("synthetic timeout after partial response")

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        timeout_after_prefix,
    )
    session = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    session.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(TimeoutError, match="partial response"):
            session.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()

    assert captured is not None
    assert captured.payload == prefix
    assert captured.safe_url == endpoint_identity_for(request.symbol)
    assert captured.content_type == ""
    assert captured.status_code is None
    assert captured.failure_kind is ProviderFailureKind.TIMEOUT
    assert captured.retry_after_seconds is None
    assert captured.body_truncated is True
    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert summary.summary.contacted_count == 1
    assert summary.summary.contact_possible_count == 0


@pytest.mark.parametrize(
    ("status", "headers", "error", "kind", "retry_after"),
    [
        (
            429,
            {"Content-Type": "text/html; charset=utf-8", "Retry-After": "7"},
            ProviderRequestFailure,
            ProviderFailureKind.THROTTLED,
            7.0,
        ),
        (
            503,
            {
                "Content-Type": "text/plain",
                "Retry-After": "Sun, 30 Aug 2026 14:00:08 GMT",
            },
            ProviderRequestFailure,
            ProviderFailureKind.TIMEOUT,
            8.0,
        ),
        (
            404,
            {"Content-Type": "text/plain"},
            ProviderRequestFailure,
            ProviderFailureKind.MALFORMED,
            None,
        ),
        (
            200,
            {"Content-Type": "text/html"},
            SourceResponseError,
            ProviderFailureKind.MALFORMED,
            None,
        ),
    ],
)
def test_session_captures_bounded_non_json_period_body_before_typed_failure(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    status: int,
    headers: dict[str, str],
    error: type[Exception],
    kind: ProviderFailureKind,
    retry_after: float | None,
) -> None:
    payload = b"bounded non-json provider error"
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(status_code=status, headers=headers, content=payload),
    )
    session = _bound_session(live_config, history_request, utc_now=lambda: STARTED)
    try:
        with pytest.raises(error) as raised:
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == payload
    assert captured.status_code == status
    assert captured.content_type == headers["Content-Type"].partition(";")[0].casefold()
    assert captured.failure_kind is kind
    assert captured.retry_after_seconds == retry_after
    if isinstance(raised.value, ProviderRequestFailure):
        assert raised.value.kind is kind
        assert raised.value.retry_after_seconds == retry_after


def test_response_metadata_helpers_reject_nonmapping_typed_and_malformed_values() -> None:
    assert live_module._bounded_content_type(object()) == ("", True)
    assert live_module._bounded_header_value(
        {"Content-Type": 7},
        "content-type",
    ) == (None, True)
    assert live_module._bounded_content_type({"Content-Type": "invalid-media-type"}) == (
        "",
        True,
    )


@pytest.mark.parametrize(
    "retry_after",
    [
        "301",
        "9" * 256,
        "7.5",
        "not-an-http-date",
        "Sun, 30 Aug 2026 14:05:01 GMT",
        " 7",
    ],
)
def test_session_captures_body_but_rejects_unbounded_or_malformed_retry_after(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    retry_after: str,
) -> None:
    payload = b"bounded throttling body"
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(
            status_code=429,
            headers={"Content-Type": "text/plain", "Retry-After": retry_after},
            content=payload,
        ),
    )
    session = _bound_session(live_config, history_request, utc_now=lambda: STARTED)
    try:
        with pytest.raises(SourceResponseError, match="Retry-After"):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == payload
    assert captured.failure_kind is ProviderFailureKind.MALFORMED
    assert captured.retry_after_seconds is None


@pytest.mark.parametrize(
    ("method", "url", "params", "kwargs"),
    [
        ("POST", "https://query2.finance.yahoo.com/v8/finance/chart/SPY", {}, {}),
        ("GET", "http://query2.finance.yahoo.com/v8/finance/chart/SPY", {}, {}),
        ("GET", "https://evil.example/v8/finance/chart/SPY", {}, {}),
        ("GET", "https://query2.finance.yahoo.com/v8/finance/chart/XLK", {}, {}),
        ("GET", "https://query2.finance.yahoo.com/v8/finance/chart/%53PY", {}, {}),
        ("GET", "https://query2.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret", {}, {}),
        ("GET", "https://query2.finance.yahoo.com/v8/finance/chart/SPY", {}, {}),
        (
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            {"range": "max", "interval": "1d"},
            {},
        ),
        (
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            {"range": "1d", "interval": "1d"},
            {"verify": False},
        ),
        (
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            {"range": "1d", "interval": "1d"},
            {"verify": "C:/unapproved/ca.pem"},
        ),
        (
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            {"range": "1d", "interval": "1d"},
            {"proxy": "https://proxy.invalid"},
        ),
    ],
)
def test_governed_session_blocks_unapproved_egress_before_transport(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    url: str,
    params: dict[str, object],
    kwargs: dict[str, object],
) -> None:
    calls = _patch_transport(monkeypatch)
    session = _bound_session(live_config, history_request)
    try:
        with pytest.raises(GovernedEgressBlockedError):
            session.request(method, url, params=params, **kwargs)
    finally:
        session.release_request()
        session.close()
    assert calls == []


def test_governed_session_blocks_inherited_websocket_transport(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    inherited_calls: list[object] = []

    def inherited_ws_connect(*args: object, **kwargs: object) -> object:
        inherited_calls.append((args, kwargs))
        pytest.fail("the governed session delegated to inherited WebSocket transport")

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "ws_connect",
        inherited_ws_connect,
    )
    session = GovernedYahooSession(live_config)
    try:
        with pytest.raises(GovernedEgressBlockedError, match="WebSocket"):
            session.ws_connect(
                "wss://query2.finance.yahoo.com/socket",
                on_message=lambda *_args: None,
                on_error=lambda *_args: None,
                on_open=lambda *_args: None,
                on_close=lambda *_args: None,
                headers={"X-Synthetic": "blocked"},
            )
    finally:
        session.close()
    assert inherited_calls == []


@pytest.mark.parametrize("crumb", ["", "secret", 1])
def test_non_none_crumb_is_blocked_without_consuming_period_request(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    crumb: object,
) -> None:
    calls = _patch_transport(monkeypatch)
    session = _bound_session(live_config, history_request)
    rejected = _history_params(history_request)
    rejected["crumb"] = crumb
    try:
        with pytest.raises(GovernedEgressBlockedError):
            session.request(
                "GET",
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=rejected,
                timeout=10.0,
            )
        assert calls == []
        session.request(
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            params=_history_params(history_request),
            timeout=10.0,
        )
        assert session.take_history_response() is not None
    finally:
        session.release_request()
        session.close()
    assert len(calls) == 1


def test_none_crumb_is_removed_before_transport(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_transport(monkeypatch)
    session = _bound_session(live_config, history_request)
    params = _history_params(history_request)
    params["crumb"] = None
    try:
        session.request(
            "GET",
            "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            params=params,
            timeout=10.0,
        )
        assert session.take_history_response() is not None
    finally:
        session.release_request()
        session.close()
    assert len(calls) == 1
    transported = calls[0]["params"]
    assert isinstance(transported, dict)
    assert "crumb" not in transported


def test_history_parameters_fail_closed_at_each_shape_boundary(
    history_request: HistoryRequest,
) -> None:
    valid = _history_params(history_request)
    missing_required = dict(valid)
    del missing_required["events"]
    wrong_exact_value = dict(valid)
    wrong_exact_value["includePrePost"] = True

    invalid_shapes: tuple[object, ...] = (
        None,
        [],
        {1: "not-a-string-key"},
        missing_required,
        wrong_exact_value,
    )
    for params in invalid_shapes:
        with pytest.raises(GovernedEgressBlockedError):
            live_module._validated_params(params, history_request)


def test_blocked_endpoint_is_both_typed_and_oserror_for_yfinance_degradation() -> None:
    failure = GovernedEgressBlockedError("safe")
    assert isinstance(failure, SourceRequestError)
    assert isinstance(failure, OSError)


@pytest.mark.parametrize(
    ("response", "error"),
    [
        (FakeResponse(status_code=302), SourceResponseError),
        (FakeResponse(status_code=401), ProviderRequestFailure),
        (FakeResponse(status_code=429), ProviderRequestFailure),
        (FakeResponse(status_code=503), ProviderRequestFailure),
        (FakeResponse(headers={"Content-Type": "text/html"}), SourceResponseError),
        (FakeResponse(content=b"x" * 2048), SourceResponseError),
        (FakeResponse(url="https://evil.example/v8/finance/chart/SPY"), SourceRequestError),
    ],
)
def test_governed_session_rejects_bad_responses(
    tmp_path: Path,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    response: FakeResponse,
    error: type[Exception],
) -> None:
    root = create_governed_root(tmp_path / "project")
    config = LiveYFinanceClientConfig(
        root=root,
        cache_path=root / "data/private/cache",
        max_response_bytes=1024,
    )
    _patch_transport(monkeypatch, lambda: response)
    session = _bound_session(config, history_request)
    try:
        with pytest.raises(error):
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()


@pytest.mark.parametrize(
    ("status", "kind"),
    [
        (401, ProviderFailureKind.UNAUTHORIZED),
        (403, ProviderFailureKind.UNAUTHORIZED),
        (429, ProviderFailureKind.THROTTLED),
        (500, ProviderFailureKind.TIMEOUT),
    ],
)
def test_http_statuses_map_to_typed_retry_categories(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    status: int,
    kind: ProviderFailureKind,
) -> None:
    _patch_transport(monkeypatch, lambda: FakeResponse(status_code=status))
    session = _bound_session(live_config, history_request)
    try:
        with pytest.raises(ProviderRequestFailure) as raised:
            session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=10.0,
            )
    finally:
        session.release_request()
        session.close()
    assert raised.value.kind is kind


def test_out_of_protocol_http_status_is_never_retryable() -> None:
    assert live_module._http_failure_kind(99) is ProviderFailureKind.MALFORMED
    assert live_module._http_failure_kind(600) is ProviderFailureKind.MALFORMED


def test_live_client_disables_exact_disk_caches_without_writes_and_is_deterministic(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_payload = b'{"chart": {"raw": true, "spacing": "preserved"}}\n'
    cache_path = cast(Path, live_config.cache_path)
    calls = _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))
    sequence: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    ticker_created_after_cache_disable: list[bool] = []
    history_arguments: list[dict[str, object]] = []

    provider = live_module.yf  # type: ignore[attr-defined]

    def reject_disk_cache_location(_path: str) -> None:
        raise AssertionError("the live boundary must not configure a filesystem cache")

    monkeypatch.setattr(
        provider,
        "set_tz_cache_location",
        reject_disk_cache_location,
    )

    class FakeTicker:
        def __init__(self, symbol: str, session: GovernedYahooSession) -> None:
            assert symbol == "SPY"
            cache_module = provider.cache
            ticker_created_after_cache_disable.append(
                type(cache_module._TzCacheManager._tz_cache) is cache_module._TzCacheDummy
                and type(cache_module._CookieCacheManager._Cookie_cache)
                is cache_module._CookieCacheDummy
                and type(cache_module._ISINCacheManager._isin_cache) is cache_module._ISINCacheDummy
            )
            assert not cache_path.exists()
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            assert self._tz == live_module._YAHOO_EXCHANGE_TIMEZONE
            history_arguments.append(kwargs)
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            return _frame()

    monkeypatch.setattr(provider, "Ticker", FakeTicker)
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(sequence),
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        receipt = pending.receipt
        assert receipt.payload == raw_payload
        assert receipt.byte_count == len(raw_payload)
        assert receipt.content_sha256 == hashlib.sha256(raw_payload).hexdigest().upper()
        assert receipt.content_type == "application/json"
        assert receipt.safe_url == "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
        assert "?" not in receipt.safe_url
        assert receipt.retrieval_started_at == STARTED
        assert receipt.retrieval_time == COMPLETED
        assert receipt.status_code == 200
        assert receipt.retry_after_seconds is None
        assert client._session.borrow_history_response() is not None
        with pytest.raises(FrozenInstanceError):
            receipt.payload = b"replacement"  # type: ignore[misc]
        page = pending.to_provider_page()
        pending.acknowledge_response_evidence()
        assert client._session.borrow_history_response() is None
    finally:
        client.close()

    assert client.mode is SourceClientMode.LIVE
    assert ticker_created_after_cache_disable == [True]
    assert not cache_path.exists()
    assert provider.config.network.retries == 0
    assert provider.config.network.proxy is None
    assert len(calls) == 1
    assert history_arguments == [
        {
            "start": "2026-08-26",
            "end": "2026-08-29",
            "interval": "1d",
            "auto_adjust": False,
            "back_adjust": False,
            "actions": True,
            "prepost": False,
            "repair": False,
            "keepna": True,
            "rounding": False,
            "timeout": 10.0,
            "raise_errors": True,
        }
    ]
    payload = json.loads(page.payload)
    assert payload["symbol"] == "SPY"
    assert payload["history_basis"] == "LATEST_REVISED_HISTORY"
    assert [row["Date"] for row in payload["rows"]] == ["2026-08-27", "2026-08-28"]
    assert page.request_identity == "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
    assert page.payload != raw_payload
    assert b"secret" not in page.payload


def test_exact_pinned_ticker_timezone_preseed_short_circuits_lookup_without_egress(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_transport(monkeypatch)
    session = GovernedYahooSession(live_config)
    ticker = live_module.yf.Ticker("SPY", session=session)  # type: ignore[attr-defined]
    assert vars(ticker)["_tz"] is None

    def fail_lookup(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("timezone lookup must be short-circuited")

    monkeypatch.setattr(ticker, "_fetch_ticker_tz", fail_lookup)
    monkeypatch.setattr(live_module.yf.cache, "get_tz_cache", fail_lookup)  # type: ignore[attr-defined]
    try:
        live_module._preseed_ticker_timezone(ticker)
        assert ticker._get_ticker_tz(timeout=10) == "America/New_York"
    finally:
        session.close()
    assert calls == []


def test_exact_pinned_yfinance_history_uses_one_ledgered_transport_without_network(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    raw_payload = _real_yfinance_chart_payload(request.symbol)
    calls = _patch_transport(
        monkeypatch,
        lambda: FakeResponse(
            url=f"{endpoint_identity_for(request.symbol)}?period=synthetic",
            content=raw_payload,
        ),
    )
    client = YFinanceLiveClient(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        with pytest.raises(SourceRequestError, match="requires fetch_governed"):
            client.fetch(request)
        pending = client.fetch_governed(request, adapter_reservation)
        page = pending.to_provider_page()
    finally:
        client.close()

    ledger.record_adapter_outcome(
        adapter_reservation,
        AdapterOutcome.SUCCEEDED,
        detail_code="PINNED_YFINANCE_FIXTURE_COMPLETE",
        recorded_at=COMPLETED,
    )
    summary = ledger.summarize(require_complete=False, recorded_at=COMPLETED)
    assert len(calls) == 1
    assert calls[0]["url"] == endpoint_identity_for(request.symbol)
    assert pending.receipt.payload == raw_payload
    assert page.request_identity == endpoint_identity_for(request.symbol)
    assert summary.summary.adapter_reservation_count == 1
    assert summary.summary.egress_reservation_count == 1
    assert summary.summary.contacted_count == 1
    assert summary.summary.authority_consumed is True


def test_ticker_timezone_preseed_rejects_type_and_history_surface_drift(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class WrongTickerType:
        def __init__(self) -> None:
            self._tz: str | None = None

        def history(self) -> None:
            return None

    with pytest.raises(SourceConfigurationError, match="timezone boundary"):
        live_module._preseed_ticker_timezone(WrongTickerType())

    class NonCallableHistoryTicker:
        def __init__(self) -> None:
            self._tz: str | None = None
            self.history = 7

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        NonCallableHistoryTicker,
    )
    with pytest.raises(SourceConfigurationError, match="timezone boundary"):
        live_module._preseed_ticker_timezone(NonCallableHistoryTicker())


@pytest.mark.parametrize("initial_timezone", ["MISSING", "UTC"])
def test_live_client_timezone_private_boundary_fails_closed_before_history_or_egress(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    initial_timezone: str,
) -> None:
    calls = _patch_transport(monkeypatch)
    history_called: list[bool] = []

    class DriftedTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            del session
            if initial_timezone != "MISSING":
                self._tz = initial_timezone

        def history(self, **_kwargs: object) -> pd.DataFrame:
            history_called.append(True)
            return _frame()

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        DriftedTicker,
    )
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: STARTED,
    )
    try:
        with pytest.raises(SourceConfigurationError, match="configuration boundary"):
            client.fetch_governed(history_request, adapter_reservation)
    finally:
        client.close()
    assert history_called == []
    assert calls == []


def test_live_client_defers_post_response_lru_cleanup_until_raw_is_available(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_transport(monkeypatch)
    cache_clears: list[str] = []
    monkeypatch.setattr(
        live_module,
        "_clear_yfinance_response_cache",
        lambda: cache_clears.append("clear"),
    )

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            return _frame()

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        FakeTicker,
    )
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == b'{"chart":{}}'
        assert cache_clears == ["clear"]
        pending.to_provider_page()
        assert cache_clears == ["clear", "clear"]
    finally:
        client.close()
    assert cache_clears == ["clear", "clear", "clear"]


@pytest.mark.parametrize(
    "bad_frame",
    [
        _frame(volume=100.5),
        _frame(volume=float("nan")),
        _frame(extra_column=True),
        _frame().drop(columns=["Open"]),
        _frame().iloc[0:0],
    ],
)
def test_live_client_rejects_schema_drift_without_leaking_values(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    bad_frame: pd.DataFrame,
) -> None:
    raw_payload = b'{"chart":{"raw":"available-before-schema-validation"}}'
    _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))
    sentinel = "SECRET_FRAME_SENTINEL_MUST_NOT_LEAK"

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            frame = bad_frame.copy()
            frame.attrs["sentinel"] = sentinel
            return frame

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        FakeTicker,
    )
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        assert client._session.borrow_history_response() is not None
        with pytest.raises(SourceSchemaError) as raised:
            pending.to_provider_page()
        pending.acknowledge_response_evidence()
        assert client._session.borrow_history_response() is None
    finally:
        client.close()
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered


def test_live_client_normalizes_provider_exception_without_secret_leak(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentinel = "SECRET_PROVIDER_EXCEPTION_MUST_NOT_LEAK"

    class FakeTicker:
        def __init__(self, _symbol: str, _session: GovernedYahooSession) -> None:
            self._tz: str | None = None

        def history(self, **_kwargs: object) -> pd.DataFrame:
            raise RuntimeError(sentinel)

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        FakeTicker,
    )
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: STARTED,
    )
    try:
        with pytest.raises(ProviderRequestFailure) as raised:
            client.fetch_governed(history_request, adapter_reservation)
    finally:
        client.close()
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert raised.value.kind is ProviderFailureKind.MALFORMED
    assert sentinel not in rendered


def test_live_client_transfers_raw_before_post_response_provider_failure(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_payload = b'{"chart":{"raw":"must-survive-parser-failure"}}'
    _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))
    sentinel = "SECRET_POST_RESPONSE_FAILURE_MUST_NOT_LEAK"

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            raise RuntimeError(sentinel)

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        FakeTicker,
    )
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        assert client._session.borrow_history_response() is not None
        with pytest.raises(ProviderRequestFailure) as raised:
            pending.to_provider_page()
        pending.acknowledge_response_evidence()
        assert client._session.borrow_history_response() is None
    finally:
        client.close()
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert raised.value.kind is ProviderFailureKind.MALFORMED
    assert sentinel not in rendered


def test_live_client_returns_non_json_http_failure_receipt_before_retry_failure(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_payload = b"bounded provider throttle page"
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(
            status_code=429,
            headers={"Content-Type": "text/html", "Retry-After": "7"},
            content=raw_payload,
        ),
    )
    cache_clears: list[str] = []
    monkeypatch.setattr(
        live_module,
        "_clear_yfinance_response_cache",
        lambda: cache_clears.append("clear"),
    )

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            raise AssertionError("the HTTP failure must propagate")

    monkeypatch.setattr(live_module.yf, "Ticker", FakeTicker)  # type: ignore[attr-defined]
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        assert pending.receipt.content_type == "text/html"
        assert pending.receipt.status_code == 429
        assert pending.receipt.retry_after_seconds == 7.0
        assert cache_clears == ["clear"]
        with pytest.raises(ProviderRequestFailure) as raised:
            pending.to_provider_page()
        assert cache_clears == ["clear", "clear"]
    finally:
        client.close()
    assert raised.value.kind is ProviderFailureKind.THROTTLED
    assert raised.value.retry_after_seconds == 7.0


def test_deferred_cleanup_failure_occurs_only_after_raw_receipt_is_available(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_payload = b'{"chart":{"raw":"persist-me-first"}}'
    _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))
    sentinel = "SECRET_DEFERRED_CLEANUP_FAILURE_MUST_NOT_LEAK"
    clear_count = 0

    def clear_cache() -> None:
        nonlocal clear_count
        clear_count += 1
        if clear_count == 2:
            raise OSError(sentinel)

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", clear_cache)

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            return _frame()

    monkeypatch.setattr(live_module.yf, "Ticker", FakeTicker)  # type: ignore[attr-defined]
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        assert clear_count == 1
        with pytest.raises(SourceConfigurationError) as raised:
            pending.to_provider_page()
    finally:
        client.close()
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert clear_count == 3
    assert sentinel not in rendered


def test_deferred_cleanup_failure_does_not_mask_typed_provider_failure(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raw_payload = b"bounded throttling page"
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(
            status_code=429,
            headers={"Content-Type": "text/plain", "Retry-After": "4"},
            content=raw_payload,
        ),
    )
    sentinel = "SECRET_SECONDARY_CLEANUP_FAILURE_MUST_NOT_LEAK"
    clear_count = 0

    def clear_cache() -> None:
        nonlocal clear_count
        clear_count += 1
        if clear_count == 2:
            raise RuntimeError(sentinel)

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", clear_cache)

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            return cast(
                pd.DataFrame,
                self.session.get(
                    "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                    params=_history_params(history_request),
                    timeout=kwargs["timeout"],
                ),
            )

    monkeypatch.setattr(live_module.yf, "Ticker", FakeTicker)  # type: ignore[attr-defined]
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        with pytest.raises(ProviderRequestFailure) as raised:
            pending.to_provider_page()
    finally:
        client.close()
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert raised.value.kind is ProviderFailureKind.THROTTLED
    assert raised.value.retry_after_seconds == 4.0
    assert any("secondary" in note.casefold() for note in raised.value.__notes__)
    assert sentinel not in rendered


def test_deferred_cleanup_cancellation_preempts_ordinary_provider_failure(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(status_code=429, headers={"Content-Type": "text/plain"}),
    )
    clear_count = 0

    def clear_cache() -> None:
        nonlocal clear_count
        clear_count += 1
        if clear_count == 2:
            raise KeyboardInterrupt

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", clear_cache)

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            return cast(
                pd.DataFrame,
                self.session.get(
                    "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                    params=_history_params(history_request),
                    timeout=kwargs["timeout"],
                ),
            )

    monkeypatch.setattr(live_module.yf, "Ticker", FakeTicker)  # type: ignore[attr-defined]
    moments: Iterator[datetime] = iter([STARTED, STARTED, STARTED, COMPLETED])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(moments),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        with pytest.raises(KeyboardInterrupt) as raised:
            pending.to_provider_page()
    finally:
        client.close()
    assert any("cancellation" in note.casefold() for note in raised.value.__notes__)


def test_fetch_cancellation_is_deferred_until_raw_receipt_can_be_persisted(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_transport(monkeypatch)
    clear_count = 0

    def clear_cache() -> None:
        nonlocal clear_count
        clear_count += 1
        if clear_count == 2:
            raise OSError("SECRET_IMMEDIATE_CLEANUP_FAILURE")

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", clear_cache)

    class FakeTicker:
        def __init__(self, _symbol: str, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **kwargs: object) -> pd.DataFrame:
            self.session.get(
                "https://query2.finance.yahoo.com/v8/finance/chart/SPY",
                params=_history_params(history_request),
                timeout=kwargs["timeout"],
            )
            raise KeyboardInterrupt

    monkeypatch.setattr(live_module.yf, "Ticker", FakeTicker)  # type: ignore[attr-defined]
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: STARTED,
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == b'{"chart":{}}'
        with pytest.raises(KeyboardInterrupt) as raised:
            pending.to_provider_page()
    finally:
        client.close()
    assert any("secondary" in note.casefold() for note in raised.value.__notes__)


def test_live_client_rejects_pagination_closed_use_and_concurrency(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    client, adapter_reservation = _governed_client(live_config, history_request)
    with pytest.raises(SourcePaginationError):
        client.fetch_page(history_request, "cursor")
    with pytest.raises(SourcePaginationError, match="raw-first"):
        client.fetch_page(history_request, None)
    assert client._fetch_lock.acquire(blocking=False)
    try:
        with pytest.raises(SourceRequestError, match="Concurrent"):
            client.fetch_governed(history_request, adapter_reservation)
        with pytest.raises(SourceRequestError, match="cannot close during"):
            client.close()
    finally:
        client._fetch_lock.release()
    client.close()
    client.close()
    with pytest.raises(SourceRequestError, match="closed"):
        client.fetch_governed(history_request, adapter_reservation)


def test_live_client_rejects_cross_instance_yfinance_runtime_race(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    client, adapter_reservation = _governed_client(live_config, history_request)
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    try:
        with pytest.raises(SourceRequestError, match="Concurrent"):
            client.fetch_governed(history_request, adapter_reservation)
    finally:
        live_module._YFINANCE_RUNTIME_LOCK.release()
    client.close()


def test_live_client_close_failure_is_typed_and_context_manager_preserves_primary(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentinel = "SECRET_CLOSE_FAILURE_MUST_NOT_LEAK"
    client = YFinanceLiveClient(live_config)

    def fail_close() -> None:
        raise OSError(sentinel)

    monkeypatch.setattr(client._session, "close", fail_close)
    with pytest.raises(SourceRequestError, match="close safely") as raised:
        client.close()
    assert sentinel not in "".join(traceback.format_exception(raised.type, raised.value, raised.tb))

    second = YFinanceLiveClient(live_config)
    monkeypatch.setattr(second._session, "close", fail_close)
    primary = RuntimeError("primary")
    with pytest.raises(RuntimeError, match="primary") as primary_raised, second:
        raise primary
    assert any("could not close safely" in note for note in primary_raised.value.__notes__)
    assert sentinel not in "".join(
        traceback.format_exception(
            primary_raised.type,
            primary_raised.value,
            primary_raised.tb,
        )
    )


def test_context_manager_gives_cancellation_precedence_during_close(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client = YFinanceLiveClient(live_config)

    def cancel_close() -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(client._session, "close", cancel_close)
    with pytest.raises(KeyboardInterrupt) as cleanup_cancelled, client:
        raise RuntimeError("ordinary primary")
    assert any("cancellation" in note.casefold() for note in cleanup_cancelled.value.__notes__)

    second = YFinanceLiveClient(live_config)

    def fail_close() -> None:
        raise OSError("SECRET_CLOSE_FAILURE")

    monkeypatch.setattr(second._session, "close", fail_close)
    with pytest.raises(KeyboardInterrupt) as primary_cancelled, second:
        raise KeyboardInterrupt
    assert any("secondary" in note.casefold() for note in primary_cancelled.value.__notes__)


def test_live_config_rejects_external_cache_and_invalid_bounds(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SourceConfigurationError, match="outside"):
        LiveYFinanceClientConfig(root=root, cache_path=tmp_path / "external")
    cache_path = root / "data/private/cache"
    with pytest.raises(SourceConfigurationError):
        LiveYFinanceClientConfig(
            root=root,
            cache_path=cache_path,
            max_requests_per_minute=True,
        )
    with pytest.raises(SourceConfigurationError):
        LiveYFinanceClientConfig(
            root=root,
            cache_path=cache_path,
            read_timeout_seconds=math.nan,
        )
    with pytest.raises(SourceConfigurationError):
        LiveYFinanceClientConfig(
            root=root,
            cache_path=cache_path,
            max_response_bytes=1,
        )


def test_live_config_none_cache_policy_inspects_no_cache_path(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")

    def forbidden_cache_inspection(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("IR-R1 no-cache policy inspected a cache pathname")

    monkeypatch.setattr(live_module, "inspect_existing_components", forbidden_cache_inspection)
    config = LiveYFinanceClientConfig(root=root, cache_path=None)

    assert config.root == root
    assert config.cache_path is None


def test_live_client_requires_exact_yfinance_version(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "__version__",
        "1.7.1",
    )
    with pytest.raises(SourceConfigurationError, match="exact locked version"):
        YFinanceLiveClient(live_config)


@pytest.mark.parametrize(
    "drift",
    ["missing_module", "manager_not_type", "database_manager_not_type", "missing_slot"],
)
def test_disk_cache_private_structure_drift_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
    drift: str,
) -> None:
    cache_module = live_module.yf.cache  # type: ignore[attr-defined]
    if drift == "missing_module":
        monkeypatch.setattr(live_module.yf, "cache", None)  # type: ignore[attr-defined]
    elif drift == "manager_not_type":
        monkeypatch.setattr(cache_module, "_TzCacheManager", object())
    elif drift == "database_manager_not_type":
        monkeypatch.setattr(cache_module, "_TzDBManager", object())
    else:
        monkeypatch.delattr(cache_module._TzCacheManager, "_tz_cache")
    with pytest.raises(SourceConfigurationError, match=r"disk-cache|disk caches"):
        live_module._disable_yfinance_disk_caches()


@pytest.mark.parametrize("initialized_surface", ["cache", "database"])
def test_live_client_fails_closed_if_a_yfinance_disk_cache_was_initialized(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
    initialized_surface: str,
) -> None:
    cache_path = cast(Path, live_config.cache_path)
    cache_module = live_module.yf.cache  # type: ignore[attr-defined]
    if initialized_surface == "cache":
        monkeypatch.setattr(cache_module._TzCacheManager, "_tz_cache", object())
    else:
        monkeypatch.setattr(cache_module._CookieDBManager, "_db", object())
    with pytest.raises(SourceConfigurationError, match="disk caches"):
        YFinanceLiveClient(live_config)
    assert not cache_path.exists()
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    live_module._YFINANCE_RUNTIME_LOCK.release()


def test_cleanup_precedence_matrix_and_sanitization_are_deterministic() -> None:
    ordinary = RuntimeError("provider secret")
    fatal = KeyboardInterrupt("cancelled")

    assert live_module._sanitized_cleanup_failure(fatal) is fatal
    sanitized = live_module._sanitized_cleanup_failure(ordinary)
    assert type(sanitized) is SourceConfigurationError
    assert "provider secret" not in str(sanitized)
    live_module._raise_with_cleanup_precedence(None, None)
    with pytest.raises(RuntimeError, match="provider secret"):
        live_module._raise_with_cleanup_precedence(None, ordinary)
    with pytest.raises(RuntimeError, match="provider secret"):
        live_module._raise_with_cleanup_precedence(ordinary, None)
    with pytest.raises(KeyboardInterrupt, match="cancelled"):
        live_module._raise_with_cleanup_precedence(fatal, ordinary)
    with pytest.raises(KeyboardInterrupt, match="cancelled"):
        live_module._raise_with_cleanup_precedence(ordinary, fatal)


def test_deferred_cleanup_is_one_shot_and_refuses_runtime_lock_race(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[bool] = []
    monkeypatch.setattr(
        live_module,
        "_clear_yfinance_response_cache",
        lambda: calls.append(True),
    )
    cleanup = live_module._DeferredYFinanceCleanup()
    cleanup.complete()
    cleanup.complete()
    assert calls == [True]

    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    try:
        raced = live_module._DeferredYFinanceCleanup()
        with pytest.raises(SourceConfigurationError, match="could not be cleaned safely"):
            raced.complete()
        with pytest.raises(SourceConfigurationError, match="could not be cleaned safely"):
            raced.complete()
    finally:
        live_module._YFINANCE_RUNTIME_LOCK.release()


def test_pending_response_handoff_guards_binding_acknowledgement_and_payload_bound(
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    acknowledgements: list[object] = []

    class OwnershipSession:
        def acknowledge_history_response(self, captured: object) -> None:
            acknowledgements.append(captured)

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", lambda: None)
    pending = live_module.PendingYFinanceHistory(
        request=history_request,
        _session=cast(GovernedYahooSession, OwnershipSession()),
        _retrieval_started_at=STARTED,
        _max_response_bytes=1,
        _cleanup=live_module._DeferredYFinanceCleanup(),
    )
    with pytest.raises(SourceResponseError, match="no captured response"):
        pending.complete_response_clock(COMPLETED, deferred_primary=None)
    with pytest.raises(SourceResponseError, match="no captured response"):
        pending.raw_response_for_persistence()

    captured = live_module._CapturedChartResponse(
        safe_url="https://query2.finance.yahoo.com/v8/finance/chart/SPY",
        payload=b"{}",
        content_type="application/json",
        status_code=200,
        failure_kind=None,
        retry_after_seconds=None,
    )
    pending.bind_captured_response(
        captured,
        frame=_frame(),
        failure_kind=None,
        retry_after_seconds=None,
        deferred_primary=None,
    )
    with pytest.raises(SourceResponseError, match="already bound"):
        pending.bind_captured_response(
            captured,
            frame=_frame(),
            failure_kind=None,
            retry_after_seconds=None,
            deferred_primary=None,
        )
    pending.acknowledge_response_evidence()
    pending.acknowledge_response_evidence()
    assert acknowledgements == [captured]
    with pytest.raises(SourceResponseError, match="aligned payload exceeded"):
        pending.to_provider_page()


def test_live_config_rejects_non_path_cache_object(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(SourceConfigurationError, match="outside its governed root"):
        LiveYFinanceClientConfig(root=root, cache_path=cast(Path, "not-a-path"))


def test_url_header_retry_and_body_helpers_cover_adversarial_shapes(
    history_request: HistoryRequest,
) -> None:
    with pytest.raises(GovernedEgressBlockedError, match="approved boundary"):
        live_module._validate_chart_url(
            " https://query2.finance.yahoo.com/v8/finance/chart/SPY",
            history_request.symbol,
            response_url=False,
        )

    class RaisingHeaders(dict[str, str]):
        def items(self) -> Never:
            raise RuntimeError("synthetic header iterator failure")

    assert live_module._bounded_header_value(RaisingHeaders(), "content-type") == (None, True)
    assert live_module._bounded_header_value(
        {"Content-Type": "application/json", "content-type": "text/plain"},
        "content-type",
    ) == (None, True)
    assert live_module._bounded_header_value({"x": 1}, "x") == (None, True)
    assert live_module._bounded_header_value({"x": "bad\nvalue"}, "x") == (None, True)
    assert live_module._bounded_content_type({"content-type": "invalid"}) == ("", True)

    huge_decimal = "9" * 5_000
    assert live_module._bounded_retry_after(
        {"retry-after": huge_decimal},
        utc_now=lambda: STARTED,
    ) == (None, True)
    assert live_module._bounded_retry_after(
        {"retry-after": "Sun, 07 Sep 2026 12:00:00"},
        utc_now=lambda: STARTED,
    ) == (None, True)

    body = live_module._BoundedResponseBody(2)
    assert body.receive(cast(bytes, "not-bytes")) != 0
    assert body.rejected is True
    with pytest.raises(SourceResponseError, match="exceeded"):
        body.payload()


@pytest.mark.parametrize(
    ("value", "integral", "expected"),
    [
        (7, True, 7),
        (7.0, True, 7),
        (7.5, True, None),
        ("7", True, None),
        (True, True, None),
        ("7", False, None),
        (float("nan"), False, None),
    ],
)
def test_json_number_accepts_only_finite_protocol_numbers(
    value: object,
    integral: bool,
    expected: int | None,
) -> None:
    if expected is None:
        with pytest.raises(SourceSchemaError):
            live_module._json_number(value, integral=integral)
    else:
        assert live_module._json_number(value, integral=integral) == expected


def test_source_aligned_payload_rejects_table_index_and_range_drift(
    history_request: HistoryRequest,
) -> None:
    invalid_tables: list[object] = [object()]
    duplicate = _frame()
    duplicate.columns = (
        "Open",
        "Open",
        "Low",
        "Close",
        "Adj Close",
        "Volume",
        "Dividends",
        "Stock Splits",
        "Capital Gains",
    )
    invalid_tables.append(duplicate)
    invalid_tables.append(_frame(extra_column=True))
    invalid_tables.append(_frame().reset_index(drop=True))
    naive = _frame()
    naive.index = naive.index.tz_localize(None)
    invalid_tables.append(naive)
    outside = _frame()
    outside.index = pd.DatetimeIndex(
        ["2026-08-25 00:00:00-04:00", "2026-08-28 00:00:00-04:00"],
        name="Date",
    )
    invalid_tables.append(outside)

    for table in invalid_tables:
        with pytest.raises(SourceSchemaError):
            live_module._source_aligned_payload(history_request, table)

    absent_capital_gains = _frame().drop(columns=["Capital Gains"])
    assert live_module._source_aligned_payload(history_request, absent_capital_gains)
    nan_capital_gains = _frame()
    nan_capital_gains.loc[nan_capital_gains.index[0], "Capital Gains"] = math.nan
    assert live_module._source_aligned_payload(history_request, nan_capital_gains)


def test_failure_normalization_covers_each_public_error_category() -> None:
    class RateLimited(Exception):
        pass

    class ConnectionLost(Exception):
        pass

    class Unauthorized(Exception):
        pass

    assert type(live_module._normalize_live_failure(SourceConfigurationError("secret"))) is (
        SourceConfigurationError
    )
    assert type(live_module._normalize_live_failure(SourceRequestError("safe"))) is (
        SourceRequestError
    )
    assert type(live_module._normalize_live_failure(SourceSchemaError("secret"))) is (
        SourceSchemaError
    )
    assert type(live_module._normalize_live_failure(SourceResponseError("secret"))) is (
        SourceResponseError
    )
    provider_cases = (
        (RateLimited(), ProviderFailureKind.THROTTLED),
        (ConnectionLost(), ProviderFailureKind.TIMEOUT),
        (Unauthorized(), ProviderFailureKind.UNAUTHORIZED),
        (ValueError(), ProviderFailureKind.MALFORMED),
    )
    for failure, expected_kind in provider_cases:
        normalized = live_module._normalize_live_failure(failure)
        assert type(normalized) is ProviderRequestFailure
        assert normalized.kind is expected_kind


def test_pending_clock_receipt_and_raw_persistence_are_exactly_bound(
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    acknowledgements: list[object] = []

    class OwnershipSession:
        def acknowledge_history_response(self, captured: object) -> None:
            acknowledgements.append(captured)

    monkeypatch.setattr(live_module, "_clear_yfinance_response_cache", lambda: None)
    pending = live_module.PendingYFinanceHistory(
        request=history_request,
        _session=cast(GovernedYahooSession, OwnershipSession()),
        _retrieval_started_at=STARTED,
        _max_response_bytes=1024,
        _cleanup=live_module._DeferredYFinanceCleanup(),
    )
    captured = live_module._CapturedChartResponse(
        safe_url=endpoint_identity_for(history_request.symbol),
        payload=b'{"chart":{"result":[]}}',
        content_type="application/json",
        status_code=200,
        failure_kind=None,
        retry_after_seconds=None,
    )

    pending.bind_captured_response(
        captured,
        frame=_frame(),
        failure_kind=None,
        retry_after_seconds=None,
        deferred_primary=None,
    )
    pending.complete_response_clock(COMPLETED, deferred_primary=None)
    assert pending.raw_response_for_persistence() is pending
    receipt = pending.receipt
    assert receipt.payload == captured.payload
    assert receipt.content_sha256 == hashlib.sha256(captured.payload).hexdigest().upper()
    assert receipt.byte_count == len(captured.payload)
    assert receipt.retrieval_started_at == STARTED
    assert receipt.retrieval_time == COMPLETED
    pending.acknowledge_response_evidence()
    assert acknowledgements == [captured]

    normalized = live_module._normalize_live_failure(
        GovernedEgressBlockedError("provider value must not survive")
    )
    assert type(normalized) is GovernedEgressBlockedError
    assert "provider value" not in str(normalized)


def test_pending_primary_does_not_depend_on_cleanup_raising(
    history_request: HistoryRequest,
) -> None:
    primary = SourceRequestError("synthetic deferred primary")
    observed: list[BaseException | None] = []

    class ReturningCleanup:
        def complete(
            self,
            supplied_primary: BaseException | None = None,
            *,
            runtime_lock_held: bool = False,
        ) -> None:
            del runtime_lock_held
            observed.append(supplied_primary)

    pending = live_module.PendingYFinanceHistory(
        request=history_request,
        _session=cast(GovernedYahooSession, object()),
        _retrieval_started_at=STARTED,
        _max_response_bytes=1024,
        _cleanup=cast(live_module._DeferredYFinanceCleanup, ReturningCleanup()),
        _deferred_primary=primary,
    )

    with pytest.raises(SourceRequestError, match="synthetic deferred primary") as raised:
        pending.to_provider_page()
    assert raised.value is primary
    assert observed == [primary]


def test_cache_and_ticker_postconditions_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    provider = live_module.yf  # type: ignore[attr-defined]
    with monkeypatch.context() as context:
        context.setattr(provider.data.YfData, "cache_get", object())
        with pytest.raises(SourceConfigurationError, match="response-cache boundary"):
            live_module._clear_yfinance_response_cache()

    class RaisingCacheGet:
        def cache_clear(self) -> Never:
            raise RuntimeError("provider cache secret")

    with monkeypatch.context() as context:
        context.setattr(provider.data.YfData, "cache_get", RaisingCacheGet())
        with pytest.raises(SourceConfigurationError, match="could not be cleared safely") as raised:
            live_module._clear_yfinance_response_cache()
        assert "provider cache secret" not in str(raised.value)

    cache_module = provider.cache
    manager = cache_module._TzCacheManager

    def sabotage_cache_install(target: object, name: str, value: object) -> None:
        if target is manager and name == "_tz_cache":
            builtins.setattr(target, name, object())
            return
        builtins.setattr(target, name, value)

    with monkeypatch.context() as context:
        context.setattr(manager, "_tz_cache", None)
        context.setattr(live_module, "setattr", sabotage_cache_install, raising=False)
        with pytest.raises(SourceConfigurationError, match="disk caches"):
            live_module._disable_yfinance_disk_caches()

    class DriftingTicker:
        def history(self, **_kwargs: object) -> None:
            return None

    ticker = DriftingTicker()

    def drifting_vars(target: object) -> dict[str, object]:
        if target is ticker:
            return {"_tz": None}
        return builtins.vars(target)

    with monkeypatch.context() as context:
        context.setattr(provider, "Ticker", DriftingTicker)
        context.setattr(live_module, "vars", drifting_vars, raising=False)
        with pytest.raises(SourceConfigurationError, match="ticker-timezone boundary"):
            live_module._preseed_ticker_timezone(ticker)


def test_session_ownership_and_bind_guards_are_exact(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    session = GovernedYahooSession(live_config)
    captured = live_module._CapturedChartResponse(
        safe_url=endpoint_identity_for(history_request.symbol),
        payload=b"{}",
        content_type="application/json",
        status_code=200,
        failure_kind=None,
        retry_after_seconds=None,
    )
    other = live_module._CapturedChartResponse(
        safe_url=endpoint_identity_for(history_request.symbol),
        payload=b'{"other":true}',
        content_type="application/json",
        status_code=200,
        failure_kind=None,
        retry_after_seconds=None,
    )
    try:
        session.bind_request(history_request)
        with pytest.raises(SourceRequestError, match="already in use"):
            session.bind_request(history_request)
        session.release_request()

        session._capture_history_response(captured)
        with pytest.raises(SourceRequestError, match="prior live response"):
            session.bind_request(history_request)
        with pytest.raises(SourceResponseError, match="ownership changed"):
            session.acknowledge_history_response(other)
        with pytest.raises(SourceResponseError, match="more than one"):
            session._capture_history_response(other)
        session.acknowledge_history_response(captured)
        with pytest.raises(SourceResponseError, match="more than one"):
            session._capture_history_response(other, replace_provisional=True)
    finally:
        session.discard_history_response()
        session.release_request()
        session.close()


def test_session_rejects_valid_period_request_with_each_forbidden_surface(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = _patch_transport(monkeypatch)
    session = _bound_session(live_config, history_request)
    url = endpoint_identity_for(history_request.symbol)
    params = _history_params(history_request)
    try:
        with pytest.raises(GovernedEgressBlockedError):
            session.request("GET", url, object(), params=params)
        with pytest.raises(GovernedEgressBlockedError, match="TLS verification"):
            session.request("GET", url, params=params, verify=False)
        with pytest.raises(GovernedEgressBlockedError, match="proxies"):
            session.request("GET", url, params=params, proxies={"https": "proxy.invalid"})
        with pytest.raises(GovernedEgressBlockedError, match="body or routing"):
            session.request("GET", url, params=params, data=b"")
        with pytest.raises(GovernedEgressBlockedError, match="timeout"):
            session.request("GET", url, params=params, timeout=True)
        with pytest.raises(GovernedEgressBlockedError, match="timeout"):
            session.request("GET", url, params=params, timeout=0.0)
    finally:
        session.release_request()
        session.close()
    assert calls == []


def test_session_retains_returned_overflow_before_typed_failure(
    tmp_path: Path,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    config = LiveYFinanceClientConfig(
        root=root,
        cache_path=root / "data/private/cache",
        max_response_bytes=1024,
    )
    body = b"x" * 1025

    def return_after_ignored_write_abort(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> FakeResponse:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(body) != len(body)
        return FakeResponse()

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        return_after_ignored_write_abort,
    )
    session = _bound_session(config, history_request)
    try:
        with pytest.raises(SourceResponseError, match="exceeded its byte boundary"):
            session.get(
                endpoint_identity_for(history_request.symbol),
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == body[:1024]
    assert captured.body_truncated is True


def test_session_fails_closed_after_retaining_bytes_when_transport_returns_none(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = b"retained before missing response object"

    def return_none_after_body(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> None:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        assert callback(payload) == len(payload)
        return None

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        return_none_after_body,
    )
    session = _bound_session(live_config, history_request)
    try:
        with pytest.raises(SourceResponseError, match="was not retained safely"):
            session.get(
                endpoint_identity_for(history_request.symbol),
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == payload


def test_session_retains_body_before_rejecting_non_integer_status(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = b"bounded invalid-status body"
    _patch_transport(
        monkeypatch,
        lambda: FakeResponse(
            status_code=cast(int, True),
            content=payload,
        ),
    )
    session = _bound_session(live_config, history_request)
    try:
        with pytest.raises(SourceResponseError, match="status is invalid"):
            session.get(
                endpoint_identity_for(history_request.symbol),
                params=_history_params(history_request),
                timeout=10.0,
            )
        captured = session.take_history_response()
    finally:
        session.release_request()
        session.close()
    assert captured is not None
    assert captured.payload == payload
    assert captured.status_code is None
    assert captured.failure_kind is ProviderFailureKind.MALFORMED


def test_ledger_session_fails_closed_if_binding_is_lost_before_egress_or_disposition(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = _first_incremental_request(history_request)
    ledger, adapter_reservation = _ledger_and_reservation(live_config, request)
    calls = _patch_transport(monkeypatch)
    missing_reservation = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    missing_reservation.bind_request(request, adapter_reservation)
    missing_reservation._adapter_reservation = None
    try:
        with pytest.raises(GovernedEgressBlockedError, match="durable adapter reservation"):
            missing_reservation.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
    finally:
        missing_reservation.release_request()
        missing_reservation.close()
    assert calls == []

    lost_ledger = GovernedYahooSession(
        live_config,
        attempt_ledger=ledger,
        utc_now=lambda: STARTED,
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )

    def return_after_losing_ledger(
        _session: object,
        method: object,
        url: object,
        **kwargs: object,
    ) -> FakeResponse:
        del method, url
        callback = kwargs.get("content_callback")
        assert callable(callback)
        payload = b"ledger-bound response"
        assert callback(payload) == len(payload)
        lost_ledger._attempt_ledger = None
        return FakeResponse(content=payload)

    monkeypatch.setattr(
        live_module.CurlSession,  # type: ignore[attr-defined]
        "request",
        return_after_losing_ledger,
    )
    lost_ledger.bind_request(request, adapter_reservation)
    try:
        with pytest.raises(SourceConfigurationError, match="lost its attempt-ledger binding"):
            lost_ledger.get(
                endpoint_identity_for(request.symbol),
                params=_history_params(request),
                timeout=10.0,
            )
        captured = lost_ledger.take_history_response()
    finally:
        lost_ledger.release_request()
        lost_ledger.close()
    assert captured is not None
    assert captured.payload == b"ledger-bound response"


def test_client_constructor_and_fetch_entry_guards_fail_before_transport(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    try:
        with pytest.raises(SourceConfigurationError, match="configured during another request"):
            YFinanceLiveClient(live_config)
    finally:
        live_module._YFINANCE_RUNTIME_LOCK.release()

    client = YFinanceLiveClient(live_config)
    _ledger, reservation = _ledger_and_reservation(
        live_config,
        _first_incremental_request(history_request),
    )
    invalid_request = history_request.model_copy(update={"start": history_request.end})
    try:
        with pytest.raises(SourceRequestError, match="no incremental attempt ledger"):
            client.fetch_governed(history_request, reservation)
        with pytest.raises(SourceRequestError, match="requires fetch_governed"):
            client.fetch(invalid_request)
    finally:
        client.close()

    ledgered_invalid = YFinanceLiveClient(live_config, attempt_ledger=_ledger)
    try:
        with pytest.raises(SourceRequestError, match="history request is invalid"):
            ledgered_invalid.fetch_governed(invalid_request, reservation)
    finally:
        ledgered_invalid.close()

    naive_clock_client = YFinanceLiveClient(
        live_config,
        attempt_ledger=_ledger,
        utc_now=lambda: STARTED.replace(tzinfo=None),
    )
    try:
        with pytest.raises(SourceRequestError, match="retrieval clock is invalid"):
            naive_clock_client.fetch_governed(history_request, reservation)
    finally:
        naive_clock_client.close()

    raced_client = YFinanceLiveClient(live_config, attempt_ledger=_ledger)

    class ClosingBetweenChecksLock:
        def acquire(self, *, blocking: bool = True) -> bool:
            del blocking
            raced_client._closed = True
            return True

        def release(self) -> None:
            return None

    with monkeypatch.context() as context:
        context.setattr(raced_client, "_fetch_lock", ClosingBetweenChecksLock())
        with pytest.raises(SourceRequestError, match="client is closed"):
            raced_client.fetch_governed(history_request, reservation)
    raced_client._closed = False
    raced_client.close()


@pytest.mark.parametrize(
    ("outcome", "error"),
    (
        ("cancel", KeyboardInterrupt),
        ("timeout", ProviderRequestFailure),
        ("silent", SourceResponseError),
    ),
)
def test_client_normalizes_each_no_response_ticker_outcome_without_network(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    outcome: str,
    error: type[BaseException],
) -> None:
    class NoResponseTicker:
        def __init__(self, _symbol: str, *, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **_kwargs: object) -> object:
            if outcome == "cancel":
                raise KeyboardInterrupt("synthetic no-response cancellation")
            if outcome == "timeout":
                raise TimeoutError("synthetic no-response timeout")
            return _frame()

    monkeypatch.setattr(live_module.yf, "Ticker", NoResponseTicker)  # type: ignore[attr-defined]
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: STARTED,
    )
    try:
        with pytest.raises(error) as raised:
            client.fetch_governed(history_request, adapter_reservation)
    finally:
        client.close()
    if type(raised.value) is ProviderRequestFailure:
        assert raised.value.kind is ProviderFailureKind.TIMEOUT


@pytest.mark.parametrize("cancel_after_response", [False, True])
def test_post_response_clock_failure_is_deferred_behind_raw_receipt(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    cancel_after_response: bool,
) -> None:
    raw_payload = b'{"chart":{"raw":true}}'
    _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))

    class ResponseThenOptionalCancellationTicker:
        def __init__(self, _symbol: str, *, session: GovernedYahooSession) -> None:
            self._tz: str | None = None
            self.session = session

        def history(self, **_kwargs: object) -> pd.DataFrame:
            self.session.get(
                endpoint_identity_for(history_request.symbol),
                params=_history_params(history_request),
                timeout=10.0,
            )
            if cancel_after_response:
                raise KeyboardInterrupt("synthetic post-response cancellation")
            return _frame()

    monkeypatch.setattr(
        live_module.yf,  # type: ignore[attr-defined]
        "Ticker",
        ResponseThenOptionalCancellationTicker,
    )
    clock = iter([STARTED, STARTED, STARTED, STARTED.replace(tzinfo=None)])
    client, adapter_reservation = _governed_client(
        live_config,
        history_request,
        utc_now=lambda: next(clock),
    )
    try:
        pending = client.fetch_governed(history_request, adapter_reservation)
        assert pending.receipt.payload == raw_payload
        pending.acknowledge_response_evidence()
        if cancel_after_response:
            with pytest.raises(KeyboardInterrupt) as raised:
                pending.to_provider_page()
            assert any("clock failure" in note for note in raised.value.__notes__)
        else:
            with pytest.raises(SourceRequestError, match="retrieval clock is invalid"):
                pending.to_provider_page()
    finally:
        client.close()


def test_client_close_runtime_cache_and_context_exit_guards(
    live_config: LiveYFinanceClientConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    raced = YFinanceLiveClient(live_config)
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    try:
        with pytest.raises(SourceRequestError, match="close during another request"):
            raced.close()
    finally:
        live_module._YFINANCE_RUNTIME_LOCK.release()
    raced.close()

    cache_failed = YFinanceLiveClient(live_config)

    def fail_cache_clear() -> Never:
        raise RuntimeError("provider cache close secret")

    with monkeypatch.context() as context:
        context.setattr(live_module, "_clear_yfinance_response_cache", fail_cache_clear)
        with pytest.raises(SourceRequestError, match="could not close safely") as raised:
            cache_failed.close()
        assert "provider cache close secret" not in str(raised.value)

    context_failed = YFinanceLiveClient(live_config)
    actual_session_close = context_failed._session.close

    def fail_session_close() -> Never:
        raise OSError("provider session close secret")

    with monkeypatch.context() as context:
        context.setattr(context_failed._session, "close", fail_session_close)
        with pytest.raises(SourceRequestError, match="could not close safely"), context_failed:
            pass
    actual_session_close()
