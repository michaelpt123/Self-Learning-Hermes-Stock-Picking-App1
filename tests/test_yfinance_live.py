"""Network-free adversarial tests for the governed live yfinance boundary."""

from __future__ import annotations

import hashlib
import json
import math
import traceback
from collections.abc import Callable, Iterator
from dataclasses import FrozenInstanceError, dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import cast
from zoneinfo import ZoneInfo

import pandas as pd  # type: ignore[import-untyped]
import pytest

from mrie.errors import (
    SourceConfigurationError,
    SourcePaginationError,
    SourceRequestError,
    SourceResponseError,
    SourceSchemaError,
)
from mrie.sources import yfinance_live as live_module
from mrie.sources.models import HistoryRequest, SourceClientMode
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure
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
    session = GovernedYahooSession(
        config,
        utc_now=utc_now,
        monotonic=monotonic,
        sleep=sleep,
    )
    session.bind_request(request)
    return session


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
                session.release_request()
                session.bind_request(history_request)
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

        session.release_request()
        session.bind_request(history_request)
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
        assert session.take_history_response() is None
    finally:
        session.release_request()
        session.close()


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
    calls = _patch_transport(monkeypatch, lambda: FakeResponse(content=raw_payload))
    sequence: Iterator[datetime] = iter([STARTED, COMPLETED])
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
            assert not live_config.cache_path.exists()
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
    client = YFinanceLiveClient(
        live_config,
        utc_now=lambda: next(sequence),
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch(history_request)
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
        assert client._session.take_history_response() is None
        with pytest.raises(FrozenInstanceError):
            receipt.payload = b"replacement"  # type: ignore[misc]
        page = pending.to_provider_page()
    finally:
        client.close()

    assert client.mode is SourceClientMode.LIVE
    assert ticker_created_after_cache_disable == [True]
    assert not live_config.cache_path.exists()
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
    client = YFinanceLiveClient(live_config, utc_now=lambda: STARTED)
    try:
        with pytest.raises(SourceConfigurationError, match="configuration boundary"):
            client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(
        live_config,
        utc_now=lambda: next(moments),
        monotonic=lambda: 0.0,
        sleep=lambda _seconds: None,
    )
    try:
        pending = client.fetch(history_request)
        assert pending.receipt.payload == raw_payload
        assert client._session.take_history_response() is None
        with pytest.raises(SourceSchemaError) as raised:
            pending.to_provider_page()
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
    client = YFinanceLiveClient(live_config, utc_now=lambda: STARTED)
    try:
        with pytest.raises(ProviderRequestFailure) as raised:
            client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
        assert pending.receipt.payload == raw_payload
        assert client._session.take_history_response() is None
        with pytest.raises(ProviderRequestFailure) as raised:
            pending.to_provider_page()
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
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
    moments: Iterator[datetime] = iter([STARTED, COMPLETED])
    client = YFinanceLiveClient(live_config, utc_now=lambda: next(moments))
    try:
        pending = client.fetch(history_request)
        with pytest.raises(KeyboardInterrupt) as raised:
            pending.to_provider_page()
    finally:
        client.close()
    assert any("cancellation" in note.casefold() for note in raised.value.__notes__)


def test_fetch_cancellation_survives_ordinary_immediate_cleanup_failure(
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
    client = YFinanceLiveClient(live_config, utc_now=lambda: STARTED)
    try:
        with pytest.raises(KeyboardInterrupt) as raised:
            client.fetch(history_request)
    finally:
        client.close()
    assert any("secondary" in note.casefold() for note in raised.value.__notes__)


def test_live_client_rejects_pagination_closed_use_and_concurrency(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    client = YFinanceLiveClient(live_config)
    with pytest.raises(SourcePaginationError):
        client.fetch_page(history_request, "cursor")
    with pytest.raises(SourcePaginationError, match="raw-first"):
        client.fetch_page(history_request, None)
    assert client._fetch_lock.acquire(blocking=False)
    try:
        with pytest.raises(SourceRequestError, match="Concurrent"):
            client.fetch(history_request)
        with pytest.raises(SourceRequestError, match="cannot close during"):
            client.close()
    finally:
        client._fetch_lock.release()
    client.close()
    client.close()
    with pytest.raises(SourceRequestError, match="closed"):
        client.fetch(history_request)


def test_live_client_rejects_cross_instance_yfinance_runtime_race(
    live_config: LiveYFinanceClientConfig,
    history_request: HistoryRequest,
) -> None:
    client = YFinanceLiveClient(live_config)
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    try:
        with pytest.raises(SourceRequestError, match="Concurrent"):
            client.fetch(history_request)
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
    cache_module = live_module.yf.cache  # type: ignore[attr-defined]
    if initialized_surface == "cache":
        monkeypatch.setattr(cache_module._TzCacheManager, "_tz_cache", object())
    else:
        monkeypatch.setattr(cache_module._CookieDBManager, "_db", object())
    with pytest.raises(SourceConfigurationError, match="disk caches"):
        YFinanceLiveClient(live_config)
    assert not live_config.cache_path.exists()
    assert live_module._YFINANCE_RUNTIME_LOCK.acquire(blocking=False)
    live_module._YFINANCE_RUNTIME_LOCK.release()
