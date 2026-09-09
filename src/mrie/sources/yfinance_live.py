"""Governed live yfinance transport and source-aligned payload boundary.

This module is intentionally the only MRIE runtime module that imports the
network-capable ``yfinance`` and ``curl_cffi`` packages. Importing it performs
no request and creates no client cache. A caller must construct the client and
invoke ``fetch`` explicitly.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import threading
import time as time_module
import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime, time
from email.utils import parsedate_to_datetime
from numbers import Integral, Real
from pathlib import Path
from typing import Final, Literal, Never, cast
from urllib.parse import unquote, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

import certifi
import pandas as pd  # type: ignore[import-untyped]
import yfinance as yf  # type: ignore[import-untyped]
from curl_cffi.curl import CURL_WRITEFUNC_ERROR
from curl_cffi.requests import Response
from curl_cffi.requests import Session as CurlSession

from mrie.errors import (
    GovernedFileError,
    PathContainmentError,
    SourceConfigurationError,
    SourcePaginationError,
    SourceRequestError,
    SourceResponseError,
    SourceSchemaError,
)
from mrie.paths import (
    governed_lexical_path,
    inspect_existing_components,
    validate_project_root,
)
from mrie.sources.adapter import parse_yfinance_payload
from mrie.sources.attempt_ledger import (
    AdapterAttemptReservation,
    EgressDisposition,
    EgressReservation,
    ImmutableAttemptLedger,
)
from mrie.sources.models import HistoryRequest, ProviderPage, SourceClientMode
from mrie.sources.retry import ProviderFailureKind, ProviderRequestFailure

_CLIENT_VERSION: Final[str] = "1.7.0"
_ALLOWED_HOSTS: Final[frozenset[str]] = frozenset({"query2.finance.yahoo.com"})
_CHART_PREFIX: Final[str] = "/v8/finance/chart/"
_EXPECTED_COLUMNS: Final[tuple[str, ...]] = (
    "Open",
    "High",
    "Low",
    "Close",
    "Adj Close",
    "Volume",
    "Dividends",
    "Stock Splits",
)
_OPTIONAL_COLUMNS: Final[frozenset[str]] = frozenset({"Capital Gains"})
_EASTERN: Final[ZoneInfo] = ZoneInfo("America/New_York")
_YFINANCE_RUNTIME_LOCK: Final[threading.Lock] = threading.Lock()
_YFINANCE_CACHE_CONFIGURATION_LOCK: Final[threading.Lock] = threading.Lock()
_MAX_RETRY_AFTER_SECONDS: Final[float] = 300.0
_MAX_RESPONSE_HEADER_VALUE_CHARS: Final[int] = 256
_LOCKED_CA_BUNDLE: Final[str] = certifi.where()
_YAHOO_EXCHANGE_TIMEZONE: Final[str] = "America/New_York"
_SECONDARY_CLEANUP_NOTE: Final[str] = "A secondary live yfinance cleanup failure was suppressed."
_CANCELLATION_PRECEDENCE_NOTE: Final[str] = (
    "An ordinary live yfinance failure was suppressed while cancellation propagated."
)


class GovernedEgressBlockedError(SourceRequestError, OSError):
    """Typed pre-egress rejection also treated as transient by yfinance internals."""


@dataclass(frozen=True, slots=True)
class YahooChartReceipt:
    """Exact final period-bounded Yahoo chart response transferred from the session."""

    symbol: str
    safe_url: str
    payload: bytes
    content_type: str
    content_sha256: str
    byte_count: int
    retrieval_started_at: datetime
    retrieval_time: datetime
    status_code: int | None
    retry_after_seconds: float | None
    body_truncated: bool = False


@dataclass(frozen=True, slots=True)
class _CapturedChartResponse:
    safe_url: str
    payload: bytes
    content_type: str
    status_code: int | None
    failure_kind: ProviderFailureKind | None
    retry_after_seconds: float | None
    body_truncated: bool = False


def _sanitized_cleanup_failure(exc: BaseException) -> BaseException:
    if not isinstance(exc, Exception):
        return exc
    return SourceConfigurationError(
        "The locked yfinance response cache could not be cleaned safely."
    )


def _raise_with_cleanup_precedence(
    primary: BaseException | None,
    cleanup: BaseException | None,
) -> None:
    """Raise failures without allowing an ordinary cleanup error to mask cancellation."""
    if primary is None:
        if cleanup is not None:
            raise cleanup
        return
    if cleanup is None:
        raise primary
    if not isinstance(primary, Exception):
        primary.add_note(_SECONDARY_CLEANUP_NOTE)
        raise primary
    if not isinstance(cleanup, Exception):
        cleanup.add_note(_CANCELLATION_PRECEDENCE_NOTE)
        raise cleanup
    primary.add_note(_SECONDARY_CLEANUP_NOTE)
    raise primary


@dataclass(slots=True)
class _DeferredYFinanceCleanup:
    """Run the post-response LRU cleanup once, after raw receipt persistence."""

    _lock: threading.Lock = field(default_factory=threading.Lock)
    _attempted: bool = False
    _failure: BaseException | None = None

    def complete(
        self,
        primary: BaseException | None = None,
        *,
        runtime_lock_held: bool = False,
    ) -> None:
        with self._lock:
            if not self._attempted:
                try:
                    if runtime_lock_held:
                        _clear_yfinance_response_cache()
                    else:
                        if not _YFINANCE_RUNTIME_LOCK.acquire(blocking=False):
                            raise SourceConfigurationError(
                                "The live yfinance cleanup cannot race another request."
                            )
                        try:
                            _clear_yfinance_response_cache()
                        finally:
                            _YFINANCE_RUNTIME_LOCK.release()
                except BaseException as exc:
                    self._failure = _sanitized_cleanup_failure(exc)
                finally:
                    self._attempted = True
            cleanup = self._failure
        _raise_with_cleanup_precedence(primary, cleanup)


@dataclass(slots=True)
class PendingYFinanceHistory:
    """Preallocated owner of one response until immutable evidence exists.

    This object is created before ticker construction.  As soon as the governed
    session has response bytes, the client binds that already-existing object to
    the session capture.  Later clock, classification, hashing, receipt, cleanup,
    and alignment failures are therefore deferred through the same object rather
    than escaping before the raw destination can persist the response.
    """

    request: HistoryRequest
    _session: GovernedYahooSession
    _retrieval_started_at: datetime
    _max_response_bytes: int
    _cleanup: _DeferredYFinanceCleanup
    _frame: object = None
    _failure_kind: ProviderFailureKind | None = None
    _retry_after_seconds: float | None = None
    _deferred_primary: BaseException | None = None
    _captured: _CapturedChartResponse | None = None
    _retrieval_time: datetime | None = None
    _ack_lock: threading.Lock = field(default_factory=threading.Lock)
    _acknowledged: bool = False

    def bind_captured_response(
        self,
        captured: _CapturedChartResponse,
        *,
        frame: object,
        failure_kind: ProviderFailureKind | None,
        retry_after_seconds: float | None,
        deferred_primary: BaseException | None,
    ) -> None:
        """Bind exactly once immediately after the session exposes its capture."""
        if self._captured is not None or self._retrieval_time is not None:
            raise SourceResponseError("Live response handoff was already bound.")
        self._captured = captured
        self._retrieval_time = self._retrieval_started_at
        self._frame = frame
        self._failure_kind = failure_kind
        self._retry_after_seconds = retry_after_seconds
        self._deferred_primary = deferred_primary

    def complete_response_clock(
        self,
        retrieval_time: datetime,
        *,
        deferred_primary: BaseException | None,
    ) -> None:
        """Record the post-response clock result or its sanitized deferred failure."""
        self._require_capture()
        self._retrieval_time = retrieval_time
        self._deferred_primary = deferred_primary

    def _require_capture(self) -> _CapturedChartResponse:
        captured = self._captured
        if captured is None or self._retrieval_time is None:
            raise SourceResponseError("Live response handoff has no captured response.")
        return captured

    @property
    def symbol(self) -> str:
        self._require_capture()
        return self.request.symbol

    @property
    def safe_url(self) -> str:
        return self._require_capture().safe_url

    @property
    def payload(self) -> bytes:
        return self._require_capture().payload

    @property
    def content_type(self) -> str:
        return self._require_capture().content_type

    @property
    def retrieval_started_at(self) -> datetime:
        self._require_capture()
        return self._retrieval_started_at

    @property
    def retrieval_time(self) -> datetime:
        self._require_capture()
        return cast(datetime, self._retrieval_time)

    @property
    def status_code(self) -> int | None:
        return self._require_capture().status_code

    @property
    def retry_after_seconds(self) -> float | None:
        return self._require_capture().retry_after_seconds

    @property
    def body_truncated(self) -> bool:
        return self._require_capture().body_truncated

    @property
    def receipt(self) -> YahooChartReceipt:
        """Render a convenience receipt; live publication uses the raw handoff."""
        payload = self.payload
        return YahooChartReceipt(
            symbol=self.symbol,
            safe_url=self.safe_url,
            payload=payload,
            content_type=self.content_type,
            content_sha256=hashlib.sha256(payload).hexdigest().upper(),
            byte_count=len(payload),
            retrieval_started_at=self.retrieval_started_at,
            retrieval_time=self.retrieval_time,
            status_code=self.status_code,
            retry_after_seconds=self.retry_after_seconds,
            body_truncated=self.body_truncated,
        )

    def raw_response_for_persistence(self) -> PendingYFinanceHistory:
        """Return the no-transform response object the destination must store first."""
        self._require_capture()
        return self

    def acknowledge_response_evidence(self) -> None:
        """Release session ownership only after immutable source evidence exists."""
        with self._ack_lock:
            if self._acknowledged:
                return
            self._session.acknowledge_history_response(self._require_capture())
            self._acknowledged = True

    def to_provider_page(self) -> ProviderPage:
        """Build the aligned page after the caller has durably handled the raw receipt."""
        if self._deferred_primary is not None:
            self._cleanup.complete(self._deferred_primary)
            raise self._deferred_primary
        if self._failure_kind is not None:
            self._cleanup.complete(
                ProviderRequestFailure(
                    self._failure_kind,
                    retry_after_seconds=self._retry_after_seconds,
                )
            )
        self._cleanup.complete()
        payload = _source_aligned_payload(self.request, self._frame)
        if len(payload) > self._max_response_bytes:
            raise SourceResponseError("Live source-aligned payload exceeded its byte boundary.")
        return ProviderPage(
            cursor=None,
            next_cursor=None,
            payload=payload,
            content_type="application/json",
            request_identity=self.safe_url,
            final_url=self.safe_url,
            retrieval_started_at=self.retrieval_started_at,
            retrieval_time=self.retrieval_time,
            complete=True,
        )


@dataclass(frozen=True, slots=True)
class LiveYFinanceClientConfig:
    """Narrow runtime configuration supplied by a later acquisition orchestrator.

    ``cache_path`` is retained only for the historical Checkpoint 3B compatibility
    path.  A value of ``None`` is the stricter IR-R1 policy: no cache pathname is
    inspected at all.  In both cases the exact pinned yfinance disk caches are
    disabled in memory before any ticker can be constructed.
    """

    root: Path
    cache_path: Path | None
    max_requests_per_minute: int = 6
    read_timeout_seconds: float = 10.0
    max_response_bytes: int = 25_000_000

    def __post_init__(self) -> None:
        if type(self.max_requests_per_minute) is not int or not (
            1 <= self.max_requests_per_minute <= 60
        ):
            raise SourceConfigurationError(
                "Live source request rate must be an integer between one and sixty."
            )
        if (
            type(self.read_timeout_seconds) not in {int, float}
            or isinstance(self.read_timeout_seconds, bool)
            or not math.isfinite(self.read_timeout_seconds)
            or not 0 < self.read_timeout_seconds <= 60
        ):
            raise SourceConfigurationError(
                "Live source timeout must be a finite positive number no greater than sixty."
            )
        if type(self.max_response_bytes) is not int or not (
            1_024 <= self.max_response_bytes <= 100_000_000
        ):
            raise SourceConfigurationError(
                "Live source response bound must be an approved positive integer."
            )
        try:
            root = validate_project_root(self.root)
            cache_path = self.cache_path
            if cache_path is not None:
                if type(cache_path) is not type(Path()):
                    raise PathContainmentError("The live source cache path is invalid.")
                cache_path = governed_lexical_path(cache_path, root)
                inspect_existing_components(cache_path, root)
        except (GovernedFileError, OSError, PathContainmentError) as exc:
            raise SourceConfigurationError(
                "The live source cache path is outside its governed root."
            ) from exc
        object.__setattr__(self, "root", root)
        object.__setattr__(self, "cache_path", cache_path)


def _disable_yfinance_disk_caches() -> None:
    """Install exact-version no-op cache objects without opening cache databases."""
    cache_module = getattr(yf, "cache", None)
    if cache_module is None:
        raise SourceConfigurationError("The locked yfinance disk-cache boundary is unavailable.")
    specifications = (
        ("_TzCacheManager", "_tz_cache", "_TzCacheDummy", "_TzDBManager"),
        (
            "_CookieCacheManager",
            "_Cookie_cache",
            "_CookieCacheDummy",
            "_CookieDBManager",
        ),
        ("_ISINCacheManager", "_isin_cache", "_ISINCacheDummy", "_ISINDBManager"),
    )
    with _YFINANCE_CACHE_CONFIGURATION_LOCK:
        resolved: list[tuple[type[object], str, type[object], object | None]] = []
        try:
            for manager_name, cache_attribute, dummy_name, db_manager_name in specifications:
                manager = getattr(cache_module, manager_name)
                dummy_type = getattr(cache_module, dummy_name)
                db_manager = getattr(cache_module, db_manager_name)
                if type(manager) is not type or type(dummy_type) is not type:
                    raise TypeError
                if type(db_manager) is not type:
                    raise TypeError
                manager_namespace = vars(manager)
                db_namespace = vars(db_manager)
                if cache_attribute not in manager_namespace or "_db" not in db_namespace:
                    raise TypeError
                current = manager_namespace[cache_attribute]
                if db_namespace["_db"] is not None:
                    raise RuntimeError
                if current is not None and type(current) is not dummy_type:
                    raise RuntimeError
                resolved.append((manager, cache_attribute, dummy_type, current))
            for manager, cache_attribute, dummy_type, current in resolved:
                if current is None:
                    setattr(manager, cache_attribute, dummy_type())
                installed = vars(manager).get(cache_attribute)
                if type(installed) is not dummy_type:
                    raise RuntimeError
        except Exception:
            raise SourceConfigurationError(
                "The locked yfinance disk caches could not be disabled safely."
            ) from None


def _preseed_ticker_timezone(ticker: object) -> None:
    """Set the frozen U.S. ETF timezone only across the exact pinned private boundary."""
    try:
        ticker_type = yf.Ticker
        if type(ticker_type) is not type or type(ticker) is not ticker_type:
            raise TypeError
        namespace = vars(ticker)
        if "_tz" not in namespace or namespace["_tz"] is not None:
            raise TypeError
        if not callable(getattr(ticker, "history", None)):
            raise TypeError
        namespace["_tz"] = _YAHOO_EXCHANGE_TIMEZONE
        if vars(ticker).get("_tz") != _YAHOO_EXCHANGE_TIMEZONE:
            raise TypeError
    except Exception:
        raise SourceConfigurationError(
            "The locked yfinance ticker-timezone boundary is unavailable."
        ) from None


class _RequestRateLimiter:
    """Serialize and pace every request that is actually permitted to egress."""

    def __init__(
        self,
        requests_per_minute: int,
        *,
        monotonic: Callable[[], float],
        sleep: Callable[[float], None],
    ) -> None:
        self._interval = 60.0 / requests_per_minute
        self._monotonic = monotonic
        self._sleep = sleep
        self._next_allowed: float | None = None
        self._lock = threading.Lock()

    def wait(self) -> None:
        """Wait until the next governed request slot without overlapping callers."""
        with self._lock:
            now = self._monotonic()
            if not math.isfinite(now):
                raise SourceRequestError("The live source rate-limit clock is invalid.")
            if self._next_allowed is not None and now < self._next_allowed:
                delay = self._next_allowed - now
                self._sleep(delay)
                observed = self._monotonic()
                if not math.isfinite(observed):
                    raise SourceRequestError("The live source rate-limit clock is invalid.")
                now = max(observed, now + delay)
            self._next_allowed = now + self._interval


def _has_unsafe_character(value: str) -> bool:
    return any(
        character.isspace() or unicodedata.category(character).startswith("C")
        for character in value
    )


def _validate_chart_url(url: object, symbol: str, *, response_url: bool) -> str:
    """Validate an exact symbol-bound chart URL without returning query material."""
    if type(url) is not str or url != url.strip() or "\\" in url or _has_unsafe_character(url):
        raise GovernedEgressBlockedError("Live source endpoint is outside the approved boundary.")
    try:
        parsed = urlsplit(url)
        port = parsed.port
        decoded_path = unquote(parsed.path, encoding="utf-8", errors="strict")
        decoded_query = unquote(parsed.query, encoding="utf-8", errors="strict")
    except (UnicodeError, ValueError):
        raise GovernedEgressBlockedError(
            "Live source endpoint is outside the approved boundary."
        ) from None
    host = parsed.hostname.casefold() if parsed.hostname else ""
    expected_path = f"{_CHART_PREFIX}{symbol}"
    if (
        parsed.scheme != "https"
        or host not in _ALLOWED_HOSTS
        or parsed.username is not None
        or parsed.password is not None
        or port not in {None, 443}
        or decoded_path != parsed.path
        or decoded_path != expected_path
        or parsed.fragment
        or (parsed.query and not response_url)
        or _has_unsafe_character(decoded_query)
    ):
        raise GovernedEgressBlockedError("Live source endpoint is outside the approved boundary.")
    return urlunsplit(("https", host, expected_path, "", ""))


def _validated_params(params: object, request: HistoryRequest) -> dict[str, object]:
    """Accept only yfinance's exact daily chart parameter shapes."""
    if params is None:
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    if not isinstance(params, Mapping) or any(type(key) is not str for key in params):
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    copied = dict(cast(Mapping[str, object], params))
    allowed = {
        "period1",
        "period2",
        "interval",
        "includePrePost",
        "events",
        "crumb",
    }
    if not set(copied) <= allowed or copied.get("interval") != "1d":
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    crumb = copied.get("crumb")
    if crumb is not None:
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    copied.pop("crumb", None)
    required = {"period1", "period2", "interval", "includePrePost", "events"}
    if not required <= set(copied):
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    period1 = copied["period1"]
    period2 = copied["period2"]
    expected_period1 = int(datetime.combine(request.start, time.min, tzinfo=_EASTERN).timestamp())
    expected_period2 = int(datetime.combine(request.end, time.min, tzinfo=_EASTERN).timestamp())
    if (
        type(period1) is not int
        or type(period2) is not int
        or period1 != expected_period1
        or period2 != expected_period2
        or copied["includePrePost"] is not False
        or copied["events"] != "div,splits,capitalGains"
    ):
        raise GovernedEgressBlockedError(
            "Live source parameters are outside the approved boundary."
        )
    return copied


def _bounded_header_value(headers: object, name: str) -> tuple[str | None, bool]:
    """Read one bounded response header without retaining unsafe provider text."""
    if not isinstance(headers, Mapping):
        return None, True
    matches: list[object] = []
    try:
        for key, value in cast(Mapping[object, object], headers).items():
            if type(key) is str and key.casefold() == name:
                matches.append(value)
    except Exception:
        return None, True
    if not matches:
        return None, False
    if len(matches) != 1 or type(matches[0]) is not str:
        return None, True
    value = matches[0]
    if (
        not value
        or len(value) > _MAX_RESPONSE_HEADER_VALUE_CHARS
        or value != value.strip()
        or any(
            not character.isascii() or ord(character) < 32 or ord(character) == 127
            for character in value
        )
    ):
        return None, True
    return value, False


def _bounded_content_type(headers: object) -> tuple[str, bool]:
    value, invalid = _bounded_header_value(headers, "content-type")
    if invalid or value is None:
        return "", True
    media_type = value.partition(";")[0].strip().casefold()
    if (
        not media_type
        or "/" not in media_type
        or any(
            not (character.isascii() and (character.isalnum() or character in "!#$&^_.+-/"))
            for character in media_type
        )
    ):
        return "", True
    return media_type, False


def _bounded_retry_after(
    headers: object,
    *,
    utc_now: Callable[[], datetime],
) -> tuple[float | None, bool]:
    value, invalid = _bounded_header_value(headers, "retry-after")
    if invalid:
        return None, True
    if value is None:
        return None, False
    seconds: float
    if value.isascii() and value.isdecimal():
        try:
            seconds = float(int(value))
        except (OverflowError, ValueError):
            return None, True
    else:
        try:
            retry_at = parsedate_to_datetime(value)
            now = utc_now()
            if (
                retry_at.tzinfo is None
                or retry_at.utcoffset() is None
                or now.tzinfo is None
                or now.utcoffset() is None
            ):
                raise ValueError
            seconds = max(0.0, (retry_at.astimezone(UTC) - now.astimezone(UTC)).total_seconds())
        except Exception:
            return None, True
    if not math.isfinite(seconds) or seconds > _MAX_RETRY_AFTER_SECONDS:
        return None, True
    return seconds, False


class _BoundedResponseBody:
    """Incrementally retain at most the configured decompressed response bytes."""

    def __init__(self, limit: int) -> None:
        self._limit = limit
        self._buffer = bytearray()
        self._rejected = False
        self._received = False

    @property
    def rejected(self) -> bool:
        return self._rejected

    @property
    def received(self) -> bool:
        return self._received

    def receive(self, chunk: bytes) -> int:
        if type(chunk) is not bytes:
            self._rejected = True
            return CURL_WRITEFUNC_ERROR
        self._received = True
        remaining = self._limit - len(self._buffer)
        if len(chunk) > remaining:
            self._buffer.extend(chunk[:remaining])
            self._rejected = True
            return CURL_WRITEFUNC_ERROR
        self._buffer.extend(chunk)
        return len(chunk)

    def retained_prefix(self) -> bytes:
        """Return only bytes accepted within the configured hard boundary."""
        return bytes(self._buffer)

    def payload(self) -> bytes:
        if self._rejected:
            raise SourceResponseError("Live source response exceeded its byte boundary.")
        return bytes(self._buffer)


def _http_failure_kind(status_code: object) -> ProviderFailureKind | None:
    if type(status_code) is not int or not 100 <= status_code <= 599:
        return ProviderFailureKind.MALFORMED
    if status_code in {401, 403}:
        return ProviderFailureKind.UNAUTHORIZED
    if status_code == 429:
        return ProviderFailureKind.THROTTLED
    if status_code == 408 or status_code >= 500:
        return ProviderFailureKind.TIMEOUT
    if not 200 <= status_code < 300:
        return ProviderFailureKind.MALFORMED
    return None


def _clear_yfinance_response_cache() -> None:
    """Prevent yfinance's process-local LRU from substituting for a new receipt."""
    cache_get = getattr(yf.data.YfData, "cache_get", None)
    clear = getattr(cache_get, "cache_clear", None)
    if not callable(clear):
        raise SourceConfigurationError(
            "The locked yfinance response-cache boundary is unavailable."
        )
    try:
        clear()
    except Exception:
        raise SourceConfigurationError(
            "The locked yfinance response cache could not be cleared safely."
        ) from None


class GovernedYahooSession(CurlSession[Response]):
    """curl_cffi session that fails closed before any unapproved egress."""

    def __init__(
        self,
        config: LiveYFinanceClientConfig,
        *,
        attempt_ledger: ImmutableAttemptLedger | None = None,
        utc_now: Callable[[], datetime] = lambda: datetime.now(UTC),
        monotonic: Callable[[], float] = time_module.monotonic,
        sleep: Callable[[float], None] = time_module.sleep,
    ) -> None:
        if attempt_ledger is not None and type(attempt_ledger) is not ImmutableAttemptLedger:
            raise SourceConfigurationError("The live source attempt-ledger identity is invalid.")
        super().__init__(
            impersonate="chrome",
            trust_env=False,
            verify=_LOCKED_CA_BUNDLE,  # type: ignore[arg-type]
            allow_redirects=False,
            max_redirects=0,
            retry=0,
            proxies={},
        )
        self._config = config
        self._attempt_ledger = attempt_ledger
        self._utc_now = utc_now
        self._limiter = _RequestRateLimiter(
            config.max_requests_per_minute,
            monotonic=monotonic,
            sleep=sleep,
        )
        self._request: HistoryRequest | None = None
        self._adapter_reservation: AdapterAttemptReservation | None = None
        self._last_safe_url: str | None = None
        self._history_response: _CapturedChartResponse | None = None
        self._period_request_sent = False
        self._state_lock = threading.Lock()

    @property
    def last_safe_url(self) -> str | None:
        """Return the secret-free identity of the last successful chart request."""
        with self._state_lock:
            return self._last_safe_url

    def bind_request(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation | None = None,
    ) -> None:
        """Bind the only symbol and date range permitted for subsequent requests."""
        if (self._attempt_ledger is None) != (adapter_reservation is None):
            raise SourceRequestError("The live source attempt-ledger binding is incomplete.")
        if adapter_reservation is not None and (
            not isinstance(adapter_reservation, AdapterAttemptReservation)
            or adapter_reservation.symbol != request.symbol
        ):
            raise SourceRequestError(
                "The live source adapter reservation does not match its request."
            )
        with self._state_lock:
            if self._request is not None:
                raise SourceRequestError("The live source session is already in use.")
            if self._history_response is not None:
                raise SourceRequestError(
                    "The prior live response has not reached durable source evidence."
                )
            self._request = request
            self._adapter_reservation = adapter_reservation
            self._last_safe_url = None
            self._period_request_sent = False

    def release_request(self) -> None:
        """Clear the active request after one sequential history operation."""
        with self._state_lock:
            self._request = None
            self._adapter_reservation = None
            self._period_request_sent = False

    def take_history_response(self) -> _CapturedChartResponse | None:
        """Transfer and forget the exact period-bounded response bytes."""
        with self._state_lock:
            captured = self._history_response
            self._history_response = None
            return captured

    def borrow_history_response(self) -> _CapturedChartResponse | None:
        """Borrow the exact response while the session retains ownership."""
        with self._state_lock:
            return self._history_response

    def acknowledge_history_response(self, captured: _CapturedChartResponse) -> None:
        """Forget only the exact response whose immutable evidence now exists."""
        with self._state_lock:
            if self._history_response is not captured:
                raise SourceResponseError(
                    "Live source response ownership changed before acknowledgement."
                )
            self._history_response = None

    def discard_history_response(self) -> None:
        """Forget any unclaimed raw response when a fetch leaves the boundary."""
        with self._state_lock:
            self._history_response = None

    def _capture_history_response(
        self,
        captured: _CapturedChartResponse,
        *,
        replace_provisional: bool = False,
    ) -> None:
        """Retain bounded period bytes before any returned-response inspection."""
        with self._state_lock:
            existing = self._history_response
            if (existing is not None and not replace_provisional) or (
                existing is None and replace_provisional
            ):
                raise SourceResponseError(
                    "Live source returned more than one period-bounded response."
                )
            self._last_safe_url = captured.safe_url
            self._history_response = captured

    def ws_connect(
        self,
        url: object,
        on_message: object = None,
        on_error: object = None,
        on_open: object = None,
        on_close: object = None,
        **kwargs: object,
    ) -> Never:
        """Block curl_cffi's direct WebSocket transport before any egress."""
        del url, on_message, on_error, on_open, on_close, kwargs
        raise GovernedEgressBlockedError(
            "Live source WebSocket access is outside the approved boundary."
        )

    def request(
        self,
        method: object,
        url: object,
        *args: object,
        **kwargs: object,
    ) -> Response:
        """Validate, pace, send, and bound one exact chart GET."""
        if args:
            raise GovernedEgressBlockedError(
                "Live source request is outside the approved boundary."
            )
        with self._state_lock:
            active = self._request
            adapter_reservation = self._adapter_reservation
            attempt_ledger = self._attempt_ledger
        if active is None or type(method) is not str or method.upper() != "GET":
            raise GovernedEgressBlockedError(
                "Live source request is outside the approved boundary."
            )
        if type(attempt_ledger) is not ImmutableAttemptLedger or adapter_reservation is None:
            raise GovernedEgressBlockedError(
                "Live source egress requires an attempt ledger and durable adapter reservation."
            )
        safe_url = _validate_chart_url(url, active.symbol, response_url=False)
        params = _validated_params(kwargs.get("params"), active)
        requested_verify = kwargs.get("verify")
        if requested_verify is not None and requested_verify is not True:
            raise GovernedEgressBlockedError("TLS verification cannot be disabled.")
        proxies = kwargs.get("proxies")
        if kwargs.get("proxy") is not None or (proxies is not None and proxies != {}):
            raise GovernedEgressBlockedError("Live source proxies are not authorized.")
        prohibited = (
            "data",
            "content",
            "json",
            "files",
            "auth",
            "proxy_auth",
            "interface",
            "doh_url",
            "cert",
            "multipart",
            "content_callback",
            "stream",
            "accept_encoding",
            "discard_cookies",
        )
        if any(kwargs.get(name) is not None for name in prohibited):
            raise GovernedEgressBlockedError("Live source request body or routing is prohibited.")

        timeout = kwargs.get("timeout", self._config.read_timeout_seconds)
        if type(timeout) not in {int, float} or isinstance(timeout, bool):
            raise GovernedEgressBlockedError("Live source timeout is outside its bound.")
        bounded_timeout = cast(int | float, timeout)
        if (
            not math.isfinite(bounded_timeout)
            or bounded_timeout <= 0
            or bounded_timeout > self._config.read_timeout_seconds
        ):
            raise GovernedEgressBlockedError("Live source timeout is outside its bound.")
        with self._state_lock:
            if self._request is not active or self._period_request_sent:
                raise GovernedEgressBlockedError(
                    "Only one period-bounded request is permitted per live fetch."
                )
            self._period_request_sent = True
        self._limiter.wait()
        response_body = _BoundedResponseBody(self._config.max_response_bytes)
        egress_reservation: EgressReservation | None = None
        transport_failure: BaseException | None = None
        response: Response | None = None
        response_returned = False
        response_captured = False
        try:
            egress_reservation = attempt_ledger.reserve_egress(
                adapter_reservation,
                safe_url,
                self._utc_now(),
            )
            response = super().request(
                method="GET",
                url=safe_url,
                params=params,
                timeout=bounded_timeout,
                allow_redirects=False,
                max_redirects=0,
                proxies={},
                proxy=None,
                verify=_LOCKED_CA_BUNDLE,  # type: ignore[arg-type]
                stream=False,
                accept_encoding="gzip, deflate, br",
                content_callback=response_body.receive,
                discard_cookies=False,
            )
            response_returned = True
            self._capture_history_response(
                _CapturedChartResponse(
                    safe_url=safe_url,
                    payload=response_body.retained_prefix(),
                    content_type="",
                    status_code=None,
                    failure_kind=ProviderFailureKind.MALFORMED,
                    retry_after_seconds=None,
                    body_truncated=response_body.rejected,
                )
            )
            response_captured = True
            if response_body.rejected:
                raise SourceResponseError("Live source response exceeded its byte boundary.")
        except BaseException as exc:
            transport_failure = exc
            if response_body.received and not response_captured:
                normalized = _normalize_live_failure(exc)
                failure_kind = (
                    normalized.kind
                    if type(normalized) is ProviderRequestFailure
                    else ProviderFailureKind.MALFORMED
                )
                self._capture_history_response(
                    _CapturedChartResponse(
                        safe_url=safe_url,
                        payload=response_body.retained_prefix(),
                        content_type="",
                        status_code=None,
                        failure_kind=(
                            ProviderFailureKind.MALFORMED
                            if response_body.rejected
                            else failure_kind
                        ),
                        retry_after_seconds=None,
                        body_truncated=True,
                    )
                )
                response_captured = True
            if response_body.rejected and isinstance(exc, Exception):
                transport_failure = SourceResponseError(
                    "Live source response exceeded its byte boundary."
                )
        disposition_failure: BaseException | None = None
        if egress_reservation is not None:
            try:
                if self._attempt_ledger is not attempt_ledger:
                    raise SourceConfigurationError(
                        "Live source egress lost its attempt-ledger binding."
                    )
                attempt_ledger.record_egress_disposition(
                    egress_reservation,
                    (
                        EgressDisposition.CONTACTED
                        if response_returned or response_body.received
                        else EgressDisposition.CONTACT_POSSIBLE
                    ),
                    recorded_at=self._utc_now(),
                )
            except BaseException as exc:
                disposition_failure = exc
        _raise_with_cleanup_precedence(transport_failure, disposition_failure)
        if response is None or not response_captured:
            raise SourceResponseError("Live source response was not retained safely.")
        content = response_body.payload()
        try:
            response.content = content
        except Exception:
            raise SourceResponseError(
                "Live source response content could not be retained safely."
            ) from None
        try:
            status_code = getattr(response, "status_code", None)
        except Exception:
            raise SourceResponseError(
                "Live source response status could not be read safely."
            ) from None
        status_code_valid = type(status_code) is int and 100 <= status_code <= 599
        captured_status_code = status_code if type(status_code) is int else None
        try:
            response_url = getattr(response, "url", None)
        except Exception:
            raise SourceResponseError(
                "Live source response URL could not be read safely."
            ) from None
        final_safe_url = _validate_chart_url(
            response_url,
            active.symbol,
            response_url=True,
        )
        try:
            headers = getattr(response, "headers", None)
        except Exception:
            raise SourceResponseError(
                "Live source response headers could not be read safely."
            ) from None
        content_type, content_type_invalid = _bounded_content_type(headers)
        status_failure = _http_failure_kind(status_code)
        retry_after_seconds: float | None = None
        retry_after_invalid = False
        if status_failure in {ProviderFailureKind.THROTTLED, ProviderFailureKind.TIMEOUT}:
            retry_after_seconds, retry_after_invalid = _bounded_retry_after(
                headers,
                utc_now=self._utc_now,
            )
        captured_failure = status_failure
        if retry_after_invalid or (
            status_failure is None and (content_type_invalid or content_type != "application/json")
        ):
            captured_failure = ProviderFailureKind.MALFORMED
        self._capture_history_response(
            _CapturedChartResponse(
                safe_url=final_safe_url,
                payload=content,
                content_type=content_type,
                status_code=captured_status_code,
                failure_kind=captured_failure,
                retry_after_seconds=retry_after_seconds,
                body_truncated=False,
            ),
            replace_provisional=True,
        )
        if retry_after_invalid:
            raise SourceResponseError("Live source Retry-After metadata is invalid.")
        if not status_code_valid:
            raise SourceResponseError("Live source response status is invalid.")
        validated_status_code = cast(int, status_code)
        if 300 <= validated_status_code < 400:
            raise SourceResponseError("Live source redirects are prohibited.")
        if status_failure is not None:
            raise ProviderRequestFailure(
                status_failure,
                retry_after_seconds=retry_after_seconds,
            )
        if content_type_invalid or content_type != "application/json":
            raise SourceResponseError("Live source response content type is not approved.")
        return response


def _json_number(value: object, *, integral: bool) -> int | float:
    if isinstance(value, bool):
        raise SourceSchemaError("Live yfinance history contains an invalid numeric value.")
    if integral:
        if isinstance(value, Integral):
            return int(value)
        if not isinstance(value, Real):
            raise SourceSchemaError("Live yfinance history contains an invalid volume value.")
        converted_integer = float(value)
        if not math.isfinite(converted_integer) or not converted_integer.is_integer():
            raise SourceSchemaError("Live yfinance history contains an invalid volume value.")
        return int(converted_integer)
    if not isinstance(value, Real):
        raise SourceSchemaError("Live yfinance history contains an invalid numeric value.")
    converted = float(value)
    if not math.isfinite(converted):
        raise SourceSchemaError("Live yfinance history contains a nonfinite value.")
    return converted


def _source_aligned_payload(request: HistoryRequest, frame: object) -> bytes:
    """Serialize an exact validated yfinance DataFrame shape deterministically."""
    if type(frame) is not pd.DataFrame:
        raise SourceSchemaError("Live yfinance history did not return the approved table type.")
    table = cast(pd.DataFrame, frame)
    columns = tuple(table.columns)
    if (
        len(columns) != len(set(columns))
        or not set(_EXPECTED_COLUMNS) <= set(columns)
        or set(columns) - set(_EXPECTED_COLUMNS) - _OPTIONAL_COLUMNS
    ):
        raise SourceSchemaError("Live yfinance history columns drifted from the approved schema.")
    if type(table.index) is not pd.DatetimeIndex:
        raise SourceSchemaError("Live yfinance history index is not an approved date index.")

    rows: list[dict[str, object]] = []
    for index, series in table.iterrows():
        if not isinstance(index, pd.Timestamp) or index.tzinfo is None:
            raise SourceSchemaError("Live yfinance history contains an invalid session date.")
        session_date = index.date()
        if session_date < request.start or session_date >= request.end:
            raise SourceSchemaError("Live yfinance history exceeded its requested date range.")
        capital_gains: float | None = None
        if "Capital Gains" in columns:
            value = series["Capital Gains"]
            if not pd.isna(value):
                capital_gains = _json_number(value, integral=False)
        row = {
            "Date": session_date.isoformat(),
            "Open": _json_number(series["Open"], integral=False),
            "High": _json_number(series["High"], integral=False),
            "Low": _json_number(series["Low"], integral=False),
            "Close": _json_number(series["Close"], integral=False),
            "Adj Close": _json_number(series["Adj Close"], integral=False),
            "Volume": _json_number(series["Volume"], integral=True),
            "Dividends": _json_number(series["Dividends"], integral=False),
            "Stock Splits": _json_number(series["Stock Splits"], integral=False),
            "Capital Gains": capital_gains,
        }
        rows.append(row)
    payload = json.dumps(
        {
            "schema_version": "mrie.yfinance_payload.v1",
            "symbol": request.symbol,
            "history_basis": "LATEST_REVISED_HISTORY",
            "interval": request.interval,
            "auto_adjust": request.auto_adjust,
            "actions": request.actions,
            "rows": rows,
        },
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    parse_yfinance_payload(payload)
    return payload


def _normalize_live_failure(
    exc: BaseException,
) -> SourceConfigurationError | SourceRequestError | SourceResponseError:
    if isinstance(exc, SourceConfigurationError):
        return SourceConfigurationError("The live yfinance configuration boundary failed.")
    if type(exc) is ProviderRequestFailure:
        return ProviderRequestFailure(exc.kind, retry_after_seconds=exc.retry_after_seconds)
    if isinstance(exc, GovernedEgressBlockedError):
        return GovernedEgressBlockedError("Live source request crossed its approved boundary.")
    if type(exc) is SourceRequestError:
        return SourceRequestError(str(exc))
    if isinstance(exc, SourceSchemaError):
        return SourceSchemaError("Live yfinance history failed schema validation.")
    if isinstance(exc, SourceResponseError):
        return SourceResponseError("Live source response failed boundary validation.")
    name = type(exc).__name__.casefold()
    if "rate" in name or "thrott" in name:
        return ProviderRequestFailure(ProviderFailureKind.THROTTLED)
    if "timeout" in name or "connection" in name or isinstance(exc, OSError):
        return ProviderRequestFailure(ProviderFailureKind.TIMEOUT)
    if "unauthor" in name or "permission" in name:
        return ProviderRequestFailure(ProviderFailureKind.UNAUTHORIZED)
    return ProviderRequestFailure(ProviderFailureKind.MALFORMED)


class YFinanceLiveClient:
    """Sequential, explicitly invoked yfinance daily-history client."""

    mode: Final[SourceClientMode] = SourceClientMode.LIVE

    def __init__(
        self,
        config: LiveYFinanceClientConfig,
        *,
        attempt_ledger: ImmutableAttemptLedger | None = None,
        utc_now: Callable[[], datetime] = lambda: datetime.now(UTC),
        monotonic: Callable[[], float] = time_module.monotonic,
        sleep: Callable[[float], None] = time_module.sleep,
    ) -> None:
        if attempt_ledger is not None and type(attempt_ledger) is not ImmutableAttemptLedger:
            raise SourceConfigurationError("The live client attempt-ledger identity is invalid.")
        if type(yf.__version__) is not str or yf.__version__ != _CLIENT_VERSION:
            raise SourceConfigurationError(
                "The live yfinance client does not match the exact locked version."
            )
        if not _YFINANCE_RUNTIME_LOCK.acquire(blocking=False):
            raise SourceConfigurationError(
                "The live yfinance client cannot be configured during another request."
            )
        try:
            _disable_yfinance_disk_caches()
            self._configure_yfinance()
        finally:
            _YFINANCE_RUNTIME_LOCK.release()
        self._config = config
        self._attempt_ledger = attempt_ledger
        self._utc_now = utc_now
        self._session = GovernedYahooSession(
            config,
            attempt_ledger=attempt_ledger,
            utc_now=utc_now,
            monotonic=monotonic,
            sleep=sleep,
        )
        self._closed = False
        self._fetch_lock = threading.Lock()

    @staticmethod
    def _configure_yfinance() -> None:
        yf.config.network.retries = 0
        yf.config.network.proxy = None
        yf.config.debug.hide_exceptions = False
        logger = logging.getLogger("yfinance")
        logger.disabled = True
        logger.propagate = False

    def fetch(self, request: HistoryRequest) -> Never:
        """Refuse live retrieval without a durable adapter-attempt reservation."""
        del request
        raise SourceRequestError(
            "Live yfinance retrieval requires fetch_governed() with an attempt ledger."
        )

    def fetch_governed(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingYFinanceHistory:
        """Fetch only after a durable outer adapter-attempt reservation."""
        if self._attempt_ledger is None:
            raise SourceRequestError("The live client has no incremental attempt ledger.")
        return self._fetch(request, adapter_reservation)

    def _fetch(
        self,
        request: HistoryRequest,
        adapter_reservation: AdapterAttemptReservation,
    ) -> PendingYFinanceHistory:
        """Execute the ledger-bound fetch path after an adapter reservation."""
        if self._closed:
            raise SourceRequestError("The live yfinance client is closed.")
        try:
            validated_request = HistoryRequest.model_validate(
                request.model_dump(mode="python", warnings=False), strict=True
            )
        except Exception:
            raise SourceRequestError("The live yfinance history request is invalid.") from None
        if not self._fetch_lock.acquire(blocking=False):
            raise SourceRequestError("Concurrent live yfinance requests are prohibited.")
        runtime_lock_acquired = False
        frame: object = None
        normalized_failure: (
            SourceConfigurationError | SourceRequestError | SourceResponseError | None
        ) = None
        deferred_primary: BaseException | None = None
        cleanup: _DeferredYFinanceCleanup | None = None
        cleanup_deferred = False
        response_handed_off = False
        try:
            if self._closed:
                raise SourceRequestError("The live yfinance client is closed.")
            if not _YFINANCE_RUNTIME_LOCK.acquire(blocking=False):
                raise SourceRequestError("Concurrent live yfinance requests are prohibited.")
            runtime_lock_acquired = True
            started = self._utc_now()
            if started.tzinfo is None or started.utcoffset() is None:
                raise SourceRequestError("The live retrieval clock is invalid.")
            self._session.bind_request(validated_request, adapter_reservation)
            self._configure_yfinance()
            _clear_yfinance_response_cache()
            cleanup = _DeferredYFinanceCleanup()
            pending = PendingYFinanceHistory(
                request=validated_request,
                _session=self._session,
                _retrieval_started_at=started,
                _max_response_bytes=self._config.max_response_bytes,
                _cleanup=cleanup,
            )
            ticker = yf.Ticker(validated_request.symbol, session=self._session)
            _preseed_ticker_timezone(ticker)
            try:
                frame = ticker.history(
                    start=validated_request.start.isoformat(),
                    end=validated_request.end.isoformat(),
                    interval="1d",
                    auto_adjust=False,
                    back_adjust=False,
                    actions=True,
                    prepost=False,
                    repair=False,
                    keepna=True,
                    rounding=False,
                    timeout=self._config.read_timeout_seconds,
                    raise_errors=True,
                )
            except BaseException as exc:
                if isinstance(exc, Exception):
                    normalized_failure = _normalize_live_failure(exc)
                else:
                    deferred_primary = exc
            captured = self._session.borrow_history_response()
            if captured is None:
                if deferred_primary is not None:
                    raise deferred_primary
                if normalized_failure is not None:
                    raise normalized_failure
                raise SourceResponseError("Live source request identity is unavailable.")

            failure_kind = captured.failure_kind
            retry_after_seconds = captured.retry_after_seconds
            if failure_kind is None and normalized_failure is not None:
                failure_kind = (
                    normalized_failure.kind
                    if type(normalized_failure) is ProviderRequestFailure
                    else ProviderFailureKind.MALFORMED
                )
                retry_after_seconds = (
                    normalized_failure.retry_after_seconds
                    if type(normalized_failure) is ProviderRequestFailure
                    else None
                )
            # Bind the preallocated owner with direct slot assignments.  There is
            # deliberately no post-response factory or digest operation here.
            pending._captured = captured
            pending._retrieval_time = started
            pending._frame = frame
            pending._failure_kind = failure_kind
            pending._retry_after_seconds = retry_after_seconds
            pending._deferred_primary = deferred_primary

            # Once a response exists, no subsequent local clock or materialization
            # failure may bypass raw-first publication.  Start with a conservative,
            # already-validated timestamp and defer any later clock failure through
            # the returned pending object.
            completed = started
            post_response_primary = deferred_primary
            try:
                observed_completion = self._utc_now()
                if (
                    observed_completion.tzinfo is None
                    or observed_completion.utcoffset() is None
                    or observed_completion < started
                ):
                    raise SourceRequestError("The live retrieval clock is invalid.")
                completed = observed_completion
            except BaseException as exc:
                clock_failure: BaseException = (
                    exc
                    if not isinstance(exc, Exception)
                    else SourceRequestError("The live retrieval clock is invalid.")
                )
                if post_response_primary is None or isinstance(post_response_primary, Exception):
                    post_response_primary = clock_failure
                elif isinstance(post_response_primary, BaseException):
                    post_response_primary.add_note(
                        "A post-response live retrieval clock failure was suppressed."
                    )

            pending._retrieval_time = completed
            pending._deferred_primary = post_response_primary
            cleanup_deferred = True
            response_handed_off = True
            return pending
        except BaseException as exc:
            primary = exc if not isinstance(exc, Exception) else _normalize_live_failure(exc)
            if cleanup is not None and not cleanup_deferred:
                cleanup.complete(primary, runtime_lock_held=runtime_lock_acquired)
            raise primary from None
        finally:
            if not response_handed_off and self._session.borrow_history_response() is None:
                self._session.discard_history_response()
            self._session.release_request()
            if runtime_lock_acquired:
                _YFINANCE_RUNTIME_LOCK.release()
            self._fetch_lock.release()

    def fetch_page(self, request: HistoryRequest, cursor: str | None) -> ProviderPage:
        """Reject the page shortcut because it would bypass durable raw persistence."""
        del request, cursor
        raise SourcePaginationError(
            "Direct live page fetch is prohibited by the raw-first source boundary."
        )

    def close(self) -> None:
        """Close the owned network session and normalize descriptor-close failures."""
        if not self._fetch_lock.acquire(blocking=False):
            raise SourceRequestError("The live yfinance client cannot close during a request.")
        runtime_lock_acquired = False
        try:
            if self._closed:
                return
            if not _YFINANCE_RUNTIME_LOCK.acquire(blocking=False):
                raise SourceRequestError(
                    "The live yfinance client cannot close during another request."
                )
            runtime_lock_acquired = True
            self._closed = True
            cache_failure: BaseException | None = None
            close_failure: BaseException | None = None
            try:
                _clear_yfinance_response_cache()
            except BaseException as exc:
                cache_failure = (
                    exc
                    if not isinstance(exc, Exception)
                    else SourceRequestError("The live yfinance client could not close safely.")
                )
            try:
                self._session.close()
            except BaseException as exc:
                close_failure = (
                    exc
                    if not isinstance(exc, Exception)
                    else SourceRequestError("The live yfinance client could not close safely.")
                )
            _raise_with_cleanup_precedence(cache_failure, close_failure)
        finally:
            if runtime_lock_acquired:
                _YFINANCE_RUNTIME_LOCK.release()
            self._fetch_lock.release()

    def __enter__(self) -> YFinanceLiveClient:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: object,
    ) -> Literal[False]:
        del exc_type, traceback
        try:
            self.close()
        except BaseException as close_error:
            if exc is None:
                raise
            if not isinstance(exc, Exception):
                exc.add_note(_SECONDARY_CLEANUP_NOTE)
            elif not isinstance(close_error, Exception):
                close_error.add_note(_CANCELLATION_PRECEDENCE_NOTE)
                raise
            else:
                exc.add_note(str(close_error))
        return False
