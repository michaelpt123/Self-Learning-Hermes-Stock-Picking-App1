"""Checkpoint 3A source mapping, adapter, retry, manifest, and storage tests."""

from __future__ import annotations

import hashlib
import json
import os
import traceback
from collections.abc import Callable
from datetime import UTC, date, datetime
from decimal import Decimal
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from typing import cast

import pytest
from pydantic import ValidationError

from mrie.errors import (
    GovernedFileError,
    ImmutableWriteError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourcePaginationError,
    SourcePartialResponseError,
    SourceRequestError,
    SourceResponseError,
    SourceRetryExhaustedError,
    SourceSchemaError,
)
from mrie.paths import safe_read_text as governed_safe_read_text
from mrie.settings import load_settings
from mrie.sources import adapter as adapter_module
from mrie.sources import storage as storage_module
from mrie.sources.adapter import YFinanceAdapter, installed_yfinance_version, parse_yfinance_payload
from mrie.sources.mapping import EXPECTED_FIELDS, YFinanceMapping, load_yfinance_mapping
from mrie.sources.models import (
    HistoryRequest,
    ProviderPage,
    SourceClientMode,
    SourceManifest,
    SourceManifestStatus,
    SourceRecord,
)
from mrie.sources.retry import (
    ProviderFailureKind,
    ProviderRequestFailure,
    RetryPolicy,
    collect_pages,
    execute_with_retry,
)
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload
from tests.support import create_governed_root

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 8, 29, 21, 5, tzinfo=UTC)


def _payload(
    *,
    symbol: str = "SPY",
    rows: list[dict[str, object]] | None = None,
) -> bytes:
    content_rows = (
        rows
        if rows is not None
        else [
            {
                "Date": "2026-08-27",
                "Open": 651.12,
                "High": 654.25,
                "Low": 650.50,
                "Close": 653.90,
                "Adj Close": 653.90,
                "Volume": 71234567,
                "Dividends": 0,
                "Stock Splits": 0,
                "Capital Gains": 0,
            },
            {
                "Date": "2026-08-28",
                "Open": 654.10,
                "High": 656.20,
                "Low": 652.75,
                "Close": 655.40,
                "Adj Close": 655.40,
                "Volume": 69876543,
                "Dividends": 0,
                "Stock Splits": 0,
                "Capital Gains": 0,
            },
        ]
    )
    return json.dumps(
        {
            "schema_version": "mrie.yfinance_payload.v1",
            "symbol": symbol,
            "history_basis": "LATEST_REVISED_HISTORY",
            "interval": "1d",
            "auto_adjust": False,
            "actions": True,
            "rows": content_rows,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _page(
    payload: bytes | None = None,
    *,
    cursor: str | None = None,
    next_cursor: str | None = None,
    complete: bool = True,
    content_type: str = "application/json; charset=utf-8",
    request_identity: str = (
        "https://query2.finance.yahoo.com/v8/finance/chart/SPY?period1=secret"
    ),
    final_url: str = "https://query2.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret",
) -> ProviderPage:
    return ProviderPage(
        cursor=cursor,
        next_cursor=next_cursor,
        payload=_payload() if payload is None else payload,
        content_type=content_type,
        request_identity=request_identity,
        final_url=final_url,
        retrieval_started_at=NOW,
        retrieval_time=NOW,
        complete=complete,
    )


class StubClient:
    """Deterministic synthetic or live-mode client with no network behavior."""

    def __init__(
        self,
        responses: list[ProviderPage | SourceRequestError],
        *,
        mode: SourceClientMode = SourceClientMode.SYNTHETIC_TEST,
    ) -> None:
        self.mode = mode
        self.responses = responses
        self.calls: list[str | None] = []

    def fetch_page(self, request: HistoryRequest, cursor: str | None) -> ProviderPage:
        assert request.symbol == "SPY"
        self.calls.append(cursor)
        response = self.responses.pop(0)
        if isinstance(response, SourceRequestError):
            raise response
        return response


@pytest.fixture
def adapter() -> YFinanceAdapter:
    settings = load_settings(environment={})
    return YFinanceAdapter(settings.source, load_yfinance_mapping(ROOT))


@pytest.fixture
def history_request() -> HistoryRequest:
    return HistoryRequest(symbol="spy", start=date(2026, 8, 26), end=date(2026, 8, 29))


def test_mapping_is_complete_versioned_and_source_neutral() -> None:
    mapping = load_yfinance_mapping(ROOT)
    assert mapping.mapping_version == "mrie.yfinance.v1"
    assert mapping.contract_version == "mrie.contracts.v1"
    assert {item.provider_field: item.canonical_field for item in mapping.fields} == EXPECTED_FIELDS
    capital_gains = next(item for item in mapping.fields if item.provider_field == "Capital Gains")
    assert capital_gains.canonical_field is None
    assert capital_gains.disposition == "PRESERVE_RAW_DATA_INSUFFICIENT"


def test_invalid_or_link_unsafe_mapping_fails_with_typed_error(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    mapping_dir = root / "config/sources"
    mapping_dir.mkdir()
    (mapping_dir / "yfinance.v1.yaml").write_text("provider_id: wrong\n", encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match="governed yfinance mapping"):
        load_yfinance_mapping(root)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda text: text + "\ncompatible_client_versions: '==1.7.0'\n",
        lambda text: text.replace("  actions: true\n", "  actions: true\n  actions: true\n"),
        lambda text: text.replace("  actions: true\n", "  actions: 1\n"),
        lambda text: text.replace("  actions: true\n", "  actions: yes\n"),
    ],
)
def test_mapping_rejects_duplicate_keys_and_inexact_boolean_tokens(
    tmp_path: Path,
    mutation: Callable[[str], str],
) -> None:
    root = create_governed_root(tmp_path / "project")
    mapping_path = root / "config/sources/yfinance.v1.yaml"
    mapping_path.parent.mkdir(parents=True)
    governed_text = (ROOT / "config/sources/yfinance.v1.yaml").read_text(encoding="utf-8")
    mapping_path.write_text(mutation(governed_text), encoding="utf-8")

    with pytest.raises(SourceConfigurationError, match="governed yfinance mapping"):
        load_yfinance_mapping(root)


def test_mapping_normalizes_deep_yaml_without_source_or_exception_leak(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    mapping_path = root / "config/sources/yfinance.v1.yaml"
    mapping_path.parent.mkdir(parents=True)
    sentinel = "SECRET_MAPPING_SENTINEL_MUST_NOT_LEAK"
    mapping_path.write_text(("[" * 2_000) + sentinel + ("]" * 2_000), encoding="utf-8")

    with pytest.raises(SourceConfigurationError, match="governed yfinance mapping") as raised:
        load_yfinance_mapping(root)

    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered
    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None


def test_mapping_rejects_duplicate_or_incomplete_fields() -> None:
    mapping = load_yfinance_mapping(ROOT)
    candidate = mapping.model_dump(mode="python")
    candidate["fields"] = [*candidate["fields"], candidate["fields"][0]]
    with pytest.raises(ValidationError, match="source mapping fields"):
        YFinanceMapping.model_validate(candidate)

    candidate = mapping.model_dump(mode="python")
    open_field = next(field for field in candidate["fields"] if field["provider_field"] == "Open")
    open_field["disposition"] = "SESSION_DATE"
    with pytest.raises(ValidationError, match="source mapping fields"):
        YFinanceMapping.model_validate(candidate)


def test_history_request_is_frozen_to_universe_and_date_order() -> None:
    assert (
        HistoryRequest(symbol="xlk", start=date(2026, 1, 1), end=date(2026, 1, 2)).symbol == "XLK"
    )
    with pytest.raises(ValueError, match="frozen MRIE universe"):
        HistoryRequest(symbol="AAPL", start=date(2026, 1, 1), end=date(2026, 1, 2))
    with pytest.raises(ValueError, match="end must be after start"):
        HistoryRequest(symbol="SPY", start=date(2026, 1, 2), end=date(2026, 1, 2))


def test_parser_accepts_lossless_distinct_price_and_action_fields() -> None:
    parsed = parse_yfinance_payload(_payload())
    assert parsed.symbol == "SPY"
    assert parsed.history_basis == "LATEST_REVISED_HISTORY"
    assert len(parsed.records) == 2
    first = parsed.records[0]
    assert str(first.open) == "651.12"
    assert str(first.adjusted_close) == "653.9"
    assert first.volume == 71234567
    assert first.cash_distribution == 0
    assert first.split_factor == 0
    assert first.capital_gains == 0


def test_parser_preserves_explicit_null_capital_gains() -> None:
    row = json.loads(_payload())["rows"][0]
    row["Capital Gains"] = None
    parsed = parse_yfinance_payload(_payload(rows=[row]))
    assert parsed.records[0].capital_gains is None


def test_parser_rejects_omitted_capital_gains_field() -> None:
    row = json.loads(_payload())["rows"][0]
    row.pop("Capital Gains")
    with pytest.raises(SourceSchemaError, match="malformed or drifted"):
        parse_yfinance_payload(_payload(rows=[row]))


@pytest.mark.parametrize(("field", "value"), [("auto_adjust", 0), ("actions", 1)])
def test_parser_rejects_numeric_tokens_for_exact_boolean_flags(
    field: str,
    value: int,
) -> None:
    payload = json.loads(_payload())
    payload[field] = value
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    with pytest.raises(SourceSchemaError, match="malformed or drifted"):
        parse_yfinance_payload(encoded)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda row: row.pop("Adj Close"),
        lambda row: row.update({"Unknown Column": 1}),
        lambda row: row.update({"High": 600}),
        lambda row: row.update({"Volume": -1}),
        lambda row: row.update({"Volume": 1.5}),
        lambda row: row.update({"Dividends": -0.1}),
        lambda row: row.update({"Open": "651.12"}),
        lambda row: row.update({"Dividends": "0.25"}),
        lambda row: row.update({"Date": 20260827}),
        lambda row: row.update({"Date": "20260827"}),
        lambda row: row.update({"Date": "2026-08-27T00:00:00"}),
        lambda row: row.update({"Date": " 2026-08-27"}),
        lambda row: row.update({"Date": "2026-W35-4"}),
        lambda row: row.update({"Open": float("nan")}),
    ],
)
def test_parser_fails_closed_on_malformed_or_drifted_rows(
    mutation: Callable[[dict[str, object]], object],
) -> None:
    row = json.loads(_payload())["rows"][0]
    mutation(row)
    with pytest.raises(SourceSchemaError, match="malformed or drifted"):
        parse_yfinance_payload(_payload(rows=[row]))


def test_parser_rejects_malformed_json_duplicate_and_unsorted_dates() -> None:
    with pytest.raises(SourceSchemaError):
        parse_yfinance_payload(b"not-json secret=must-not-leak")
    rows = json.loads(_payload())["rows"]
    with pytest.raises(SourceSchemaError):
        parse_yfinance_payload(_payload(rows=[rows[0], rows[0]]))
    with pytest.raises(SourceSchemaError):
        parse_yfinance_payload(_payload(rows=list(reversed(rows))))
    with pytest.raises(SourceSchemaError):
        parse_yfinance_payload(_payload(rows=[]))


def test_parser_rejects_duplicate_json_keys_at_every_object_depth() -> None:
    root_duplicate = _payload().replace(
        b'"symbol":"SPY"',
        b'"symbol":"SPY","symbol":"XLK"',
        1,
    )
    nested_duplicate = _payload().replace(
        b'"Open":651.12',
        b'"Open":651.12,"Open":652.00',
        1,
    )
    for payload in (root_duplicate, nested_duplicate):
        with pytest.raises(SourceSchemaError, match="malformed or drifted"):
            parse_yfinance_payload(payload)


def test_parser_normalizes_deep_json_recursion_failure() -> None:
    deeply_nested = (b"[" * 5_000) + b"0" + (b"]" * 5_000)
    with pytest.raises(SourceSchemaError, match="malformed or drifted"):
        parse_yfinance_payload(deeply_nested)


def test_parser_normalizes_extreme_numeric_exponent_failure() -> None:
    extreme_number = _payload().replace(
        b'"Open":651.12',
        b'"Open":1e999999999999999999999',
        1,
    )
    with pytest.raises(SourceSchemaError, match="malformed or drifted"):
        parse_yfinance_payload(extreme_number)


def test_parser_rejects_hostile_bytes_subclass_without_invoking_decode() -> None:
    sentinel = "SECRET_BYTES_DECODE_SENTINEL_MUST_NOT_LEAK"

    class HostilePayload(bytes):
        def decode(self, *_args: object, **_kwargs: object) -> str:
            raise RuntimeError(sentinel)

    with pytest.raises(SourceSchemaError, match="malformed or drifted") as exc_info:
        parse_yfinance_payload(HostilePayload(_payload()))

    assert sentinel not in str(exc_info.value)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"high": Decimal("12"), "low": Decimal("11"), "close": Decimal("12")},
            "low is above",
        ),
        ({"capital_gains": Decimal("-1")}, "capital gains"),
        ({"split_factor": Decimal("-1")}, "distribution and split"),
    ],
)
def test_source_record_rejects_additional_invalid_market_values(
    changes: dict[str, object],
    message: str,
) -> None:
    values: dict[str, object] = {
        "session_date": date(2026, 8, 28),
        "open": Decimal("10"),
        "high": Decimal("10"),
        "low": Decimal("9"),
        "close": Decimal("10"),
        "adjusted_close": Decimal("10"),
        "volume": 1,
    }
    values.update(changes)
    with pytest.raises(ValidationError, match=message):
        SourceRecord.model_validate(values)


def test_provider_page_requires_aware_ordered_timestamps() -> None:
    page = _page().model_dump(mode="python")
    page["retrieval_started_at"] = datetime(2026, 8, 29, 21, 5)
    with pytest.raises(ValidationError, match="timezone-aware"):
        ProviderPage.model_validate(page)

    page = _page().model_dump(mode="python")
    page["retrieval_started_at"] = NOW.replace(hour=22)
    with pytest.raises(ValidationError, match="precedes retrieval start"):
        ProviderPage.model_validate(page)


def test_request_identity_allowlist_strips_query_and_fragment() -> None:
    safe = safe_request_identity(
        "https://query2.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret#token",
        expected_symbol="SPY",
        allowed_hosts=("query1.finance.yahoo.com", "query2.finance.yahoo.com"),
        allowed_path_prefixes=("/v8/finance/chart/",),
    )
    assert safe == "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
    assert "secret" not in safe and "token" not in safe


@pytest.mark.parametrize(
    "url",
    [
        "http://query1.finance.yahoo.com/v8/finance/chart/SPY",
        "https://evil.example/v8/finance/chart/SPY",
        "https://user:password@query1.finance.yahoo.com/v8/finance/chart/SPY",
        "https://query1.finance.yahoo.com:444/v8/finance/chart/SPY",
        "https://query1.finance.yahoo.com:notaport/v8/finance/chart/SPY",
        "https://query1.finance.yahoo.com/other/SPY",
        "https://query1.finance.yahoo.com/v8/finance/chart/AAPL",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY/secret-token",
        "https://query1.finance.yahoo.com/v8/finance/chart/%53PY",
        "https://query1.finance.yahoo.com/v8/finance/chart/../SPY",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY%5Csecret",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY%0Asecret",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY\\secret",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY\n",
        " https://query1.finance.yahoo.com/v8/finance/chart/SPY",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY ",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=secret ",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\\value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\x00value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\x01value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\x08value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY#bad\x0evalue",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\x85value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY#bad\u202evalue",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\u2066value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad\ud800value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY#bad\udfffvalue",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY?crumb=bad%C2%85value",
        "https://query1.finance.yahoo.com/v8/finance/chart/SPY#bad%E2%80%AEvalue",
        "not-a-url",
    ],
)
def test_request_identity_rejects_unapproved_endpoint(url: str) -> None:
    with pytest.raises(SourceResponseError, match=r"boundary|invalid") as exc_info:
        safe_request_identity(
            url,
            expected_symbol="SPY",
            allowed_hosts=("query1.finance.yahoo.com",),
            allowed_path_prefixes=("/v8/finance/chart/",),
        )
    assert "password" not in str(exc_info.value)


def test_request_identity_rejects_hostile_string_subclass_without_invoking_strip() -> None:
    sentinel = "SECRET_URL_STRIP_SENTINEL_MUST_NOT_LEAK"

    class HostileUrl(str):
        def strip(self, *_args: object, **_kwargs: object) -> str:
            raise RuntimeError(sentinel)

    with pytest.raises(SourceResponseError, match="invalid") as exc_info:
        safe_request_identity(
            HostileUrl("https://query1.finance.yahoo.com/v8/finance/chart/SPY"),
            expected_symbol="SPY",
            allowed_hosts=("query1.finance.yahoo.com",),
            allowed_path_prefixes=("/v8/finance/chart/",),
        )

    assert sentinel not in str(exc_info.value)


def test_bounded_retry_honors_throttle_timeout_and_deterministic_jitter() -> None:
    results: list[str | ProviderRequestFailure] = [
        ProviderRequestFailure(ProviderFailureKind.THROTTLED, retry_after_seconds=4.0),
        ProviderRequestFailure(ProviderFailureKind.TIMEOUT),
        "complete",
    ]
    delays: list[float] = []

    def operation() -> str:
        result = results.pop(0)
        if isinstance(result, ProviderRequestFailure):
            raise result
        return result

    actual = execute_with_retry(
        operation,
        policy=RetryPolicy(3, 1.0, 8.0, 0.2),
        sleep=delays.append,
        jitter_fraction=lambda: 0.5,
    )
    assert actual == "complete"
    assert delays == [4.0, 2.1]


def test_unauthorized_is_not_retried_or_leaked() -> None:
    calls = 0

    def operation() -> str:
        nonlocal calls
        calls += 1
        raise ProviderRequestFailure(ProviderFailureKind.UNAUTHORIZED)

    with pytest.raises(ProviderRequestFailure, match="UNAUTHORIZED") as exc_info:
        execute_with_retry(
            operation,
            policy=RetryPolicy(3, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("unauthorized response was retried"),
            jitter_fraction=lambda: 0.0,
        )
    assert calls == 1
    assert "credential" not in str(exc_info.value).casefold()


def test_nonretryable_failure_is_reconstructed_without_mutable_exception_leaks() -> None:
    sentinel = "SECRET_RETRY_SENTINEL_MUST_NOT_LEAK"
    failure = ProviderRequestFailure(ProviderFailureKind.UNAUTHORIZED)
    failure.args = (sentinel,)
    failure.add_note(sentinel)
    failure.__cause__ = RuntimeError(sentinel)
    failure.__context__ = ValueError(sentinel)

    with pytest.raises(ProviderRequestFailure, match="UNAUTHORIZED") as raised:
        execute_with_retry(
            lambda: (_ for _ in ()).throw(failure),
            policy=RetryPolicy(3, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("unauthorized response was retried"),
            jitter_fraction=lambda: 0.0,
        )

    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert raised.value is not failure
    assert sentinel not in rendered
    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None


def test_timeout_exhaustion_is_bounded() -> None:
    calls = 0

    def operation() -> str:
        nonlocal calls
        calls += 1
        raise ProviderRequestFailure(ProviderFailureKind.TIMEOUT)

    with pytest.raises(SourceRetryExhaustedError, match="bounded retry"):
        execute_with_retry(
            operation,
            policy=RetryPolicy(2, 0.0, 0.0, 0.0),
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )
    assert calls == 2


def test_retry_after_above_bound_stops_without_an_early_retry() -> None:
    calls = 0

    def operation() -> str:
        nonlocal calls
        calls += 1
        raise ProviderRequestFailure(
            ProviderFailureKind.THROTTLED,
            retry_after_seconds=120.0,
        )

    with pytest.raises(SourceRetryExhaustedError, match="retry delay exceeds"):
        execute_with_retry(
            operation,
            policy=RetryPolicy(3, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("provider retry delay was shortened"),
            jitter_fraction=lambda: 0.0,
        )
    assert calls == 1


def test_retry_after_above_bound_is_rejected_before_jitter_callback() -> None:
    jitter_called = False

    def failing_jitter() -> float:
        nonlocal jitter_called
        jitter_called = True
        raise RuntimeError("SECRET_JITTER_SENTINEL_MUST_NOT_ESCAPE")

    with pytest.raises(SourceRetryExhaustedError, match="retry delay exceeds"):
        execute_with_retry(
            lambda: (_ for _ in ()).throw(
                ProviderRequestFailure(
                    ProviderFailureKind.THROTTLED,
                    retry_after_seconds=120.0,
                )
            ),
            policy=RetryPolicy(3, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("over-cap retry reached sleep"),
            jitter_fraction=failing_jitter,
        )
    assert jitter_called is False


@pytest.mark.parametrize("invalid_jitter", [True, float("nan")])
def test_retry_rejects_invalid_runtime_jitter_fraction(invalid_jitter: object) -> None:
    responses: list[str | ProviderRequestFailure] = [
        ProviderRequestFailure(ProviderFailureKind.TIMEOUT),
        "unreachable",
    ]

    def operation() -> str:
        result = responses.pop(0)
        if isinstance(result, ProviderRequestFailure):
            raise result
        return result

    with pytest.raises(ValueError, match="jitter fraction"):
        execute_with_retry(
            operation,
            policy=RetryPolicy(2, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("invalid jitter reached sleep"),
            jitter_fraction=lambda: cast(float, invalid_jitter),
        )


@pytest.mark.parametrize(
    "retry_after",
    [-1.0, float("nan"), float("inf"), True, "1.0", object()],
)
def test_provider_failure_rejects_invalid_retry_after(retry_after: object) -> None:
    with pytest.raises(ValueError, match="finite, nonnegative number"):
        ProviderRequestFailure(
            ProviderFailureKind.THROTTLED,
            retry_after_seconds=cast(float, retry_after),
        )


def test_provider_failure_rejects_wrong_kind_before_message_formatting() -> None:
    with pytest.raises(ValueError, match="ProviderFailureKind"):
        ProviderRequestFailure(cast(ProviderFailureKind, "THROTTLED"))


@pytest.mark.parametrize(
    ("attribute", "value"),
    [("retry_after_seconds", "120"), ("kind", "THROTTLED")],
)
def test_retry_revalidates_mutated_failure_metadata_before_use(
    attribute: str,
    value: object,
) -> None:
    failure = ProviderRequestFailure(
        ProviderFailureKind.THROTTLED,
        retry_after_seconds=1.0,
    )
    setattr(failure, attribute, value)

    with pytest.raises(SourceRequestError, match="retry metadata is invalid"):
        execute_with_retry(
            lambda: (_ for _ in ()).throw(failure),
            policy=RetryPolicy(2, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("invalid retry metadata reached sleep"),
            jitter_fraction=lambda: 0.0,
        )


@pytest.mark.parametrize(
    "kind",
    [ProviderFailureKind.UNAUTHORIZED, ProviderFailureKind.THROTTLED],
)
def test_retry_rejects_hostile_numeric_subclasses_without_invoking_them(
    kind: ProviderFailureKind,
) -> None:
    sentinel = "SECRET_HOSTILE_FLOAT_SENTINEL_MUST_NOT_LEAK"

    class HostileFloat(float):
        def __lt__(self, other: object) -> bool:
            del other
            raise RuntimeError(sentinel)

    failure = ProviderRequestFailure(kind, retry_after_seconds=1.0)
    failure.retry_after_seconds = HostileFloat(1.0)

    with pytest.raises(SourceRequestError, match="retry metadata is invalid") as raised:
        execute_with_retry(
            lambda: (_ for _ in ()).throw(failure),
            policy=RetryPolicy(2, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("hostile retry metadata reached sleep"),
            jitter_fraction=lambda: 0.0,
        )

    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered


def test_retry_rejects_provider_failure_subclass_without_metadata_descriptor_access() -> None:
    sentinel = "SECRET_FAILURE_DICT_SENTINEL_MUST_NOT_LEAK"

    class HostileFailure(ProviderRequestFailure):
        @property
        def __dict__(self) -> dict[str, object]:  # type: ignore[override]
            raise RuntimeError(sentinel)

    failure = HostileFailure(ProviderFailureKind.TIMEOUT)
    with pytest.raises(SourceRequestError, match="retry metadata is invalid") as raised:
        execute_with_retry(
            lambda: (_ for _ in ()).throw(failure),
            policy=RetryPolicy(2, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("hostile failure subclass reached sleep"),
            jitter_fraction=lambda: 0.0,
        )
    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered


@pytest.mark.parametrize("attribute", ["retry_after_seconds", "kind"])
def test_retry_rejects_deleted_failure_metadata_with_typed_error(attribute: str) -> None:
    failure = ProviderRequestFailure(
        ProviderFailureKind.THROTTLED,
        retry_after_seconds=1.0,
    )
    delattr(failure, attribute)

    with pytest.raises(SourceRequestError, match="retry metadata is invalid"):
        execute_with_retry(
            lambda: (_ for _ in ()).throw(failure),
            policy=RetryPolicy(2, 1.0, 8.0, 0.0),
            sleep=lambda _seconds: pytest.fail("missing retry metadata reached sleep"),
            jitter_fraction=lambda: 0.0,
        )


@pytest.mark.parametrize(
    "values",
    [
        (0, 1.0, 8.0, 0.0),
        (1, -1.0, 8.0, 0.0),
        (1, 9.0, 8.0, 0.0),
    ],
)
def test_retry_policy_rejects_invalid_bounds(values: tuple[int, float, float, float]) -> None:
    with pytest.raises(ValueError):
        RetryPolicy(*values)


@pytest.mark.parametrize(
    "values",
    [
        (True, 1.0, 8.0, 0.0),
        ("3", 1.0, 8.0, 0.0),
        (3, True, 8.0, 0.0),
        (3, "1.0", 8.0, 0.0),
        (3, float("nan"), 8.0, 0.0),
        (3, 1.0, float("inf"), 0.0),
        (3, 1.0, 8.0, float("-inf")),
    ],
)
def test_retry_policy_rejects_wrong_type_boolean_and_nonfinite_values(
    values: tuple[object, object, object, object],
) -> None:
    max_attempts, base_backoff, max_backoff, jitter = values
    with pytest.raises(ValueError):
        RetryPolicy(
            cast(int, max_attempts),
            cast(float, base_backoff),
            cast(float, max_backoff),
            cast(float, jitter),
        )


def test_retry_policy_rejects_hostile_integer_subclass_without_comparison() -> None:
    sentinel = "SECRET_HOSTILE_INT_SENTINEL_MUST_NOT_LEAK"

    class HostileInt(int):
        def __le__(self, other: object) -> bool:
            del other
            raise RuntimeError(sentinel)

    with pytest.raises(ValueError, match="max attempts must be an integer") as raised:
        RetryPolicy(HostileInt(3), 1.0, 8.0, 0.0)
    assert sentinel not in str(raised.value)


@pytest.mark.parametrize(("jitter", "expected"), [(-1.0, 1.0), (2.0, 1.25)])
def test_retry_jitter_is_clamped(jitter: float, expected: float) -> None:
    responses: list[str | ProviderRequestFailure] = [
        ProviderRequestFailure(ProviderFailureKind.TIMEOUT),
        "complete",
    ]
    delays: list[float] = []

    def operation() -> str:
        result = responses.pop(0)
        if isinstance(result, ProviderRequestFailure):
            raise result
        return result

    assert (
        execute_with_retry(
            operation,
            policy=RetryPolicy(2, 1.0, 8.0, 0.25),
            sleep=delays.append,
            jitter_fraction=lambda: jitter,
        )
        == "complete"
    )
    assert delays == [expected]


def test_pagination_is_ordered_and_complete() -> None:
    pages = {
        None: _page(cursor=None, next_cursor="page-2"),
        "page-2": _page(cursor="page-2", next_cursor=None),
    }
    requested: list[str | None] = []

    def fetch(cursor: str | None) -> ProviderPage:
        requested.append(cursor)
        return pages[cursor]

    result = collect_pages(
        fetch,
        policy=RetryPolicy(1, 0.0, 0.0, 0.0),
        max_pages=2,
        sleep=lambda _seconds: None,
        jitter_fraction=lambda: 0.0,
    )
    assert len(result) == 2
    assert requested == [None, "page-2"]


def test_partial_repeated_and_excess_pagination_fail_closed() -> None:
    with pytest.raises(ValueError, match="positive"):
        collect_pages(
            lambda _cursor: _page(),
            policy=RetryPolicy(1, 0.0, 0.0, 0.0),
            max_pages=0,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )
    with pytest.raises(SourcePaginationError, match="did not match"):
        collect_pages(
            lambda _cursor: _page(cursor="unexpected"),
            policy=RetryPolicy(1, 0.0, 0.0, 0.0),
            max_pages=1,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )
    with pytest.raises(SourcePartialResponseError):
        collect_pages(
            lambda _cursor: _page(complete=False),
            policy=RetryPolicy(1, 0.0, 0.0, 0.0),
            max_pages=1,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )
    with pytest.raises(SourcePaginationError):
        collect_pages(
            lambda cursor: _page(cursor=cursor, next_cursor="same"),
            policy=RetryPolicy(1, 0.0, 0.0, 0.0),
            max_pages=2,
            sleep=lambda _seconds: None,
            jitter_fraction=lambda: 0.0,
        )


def test_pagination_rejects_boolean_and_hostile_integer_bounds_without_comparison() -> None:
    sentinel = "SECRET_MAX_PAGES_SENTINEL_MUST_NOT_LEAK"

    class HostileInt(int):
        def __lt__(self, other: object) -> bool:
            del other
            raise RuntimeError(sentinel)

    for max_pages in (True, HostileInt(0)):
        with pytest.raises(ValueError, match="maximum pages must be positive") as raised:
            collect_pages(
                lambda _cursor: _page(),
                policy=RetryPolicy(1, 0.0, 0.0, 0.0),
                max_pages=cast(int, max_pages),
                sleep=lambda _seconds: None,
                jitter_fraction=lambda: 0.0,
            )
        assert sentinel not in str(raised.value)


def test_adapter_success_builds_secret_free_complete_manifest(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    governed_version_roots: list[Path] = []

    def governed_version(root: Path | None = None) -> str:
        assert root is not None
        governed_version_roots.append(root)
        return "1.7.0"

    monkeypatch.setattr(adapter_module, "installed_yfinance_version", governed_version)
    result = adapter.retrieve(history_request, StubClient([_page()]))
    manifest = adapter.build_synthetic_manifest(result, run_id="run-20260829")
    payload = manifest.model_dump(mode="json")
    schema = json.loads(
        (ROOT / "docs/contracts/v1/schemas/source_manifest.schema.json").read_text(encoding="utf-8")
    )
    assert set(payload) == set(schema["properties"])
    assert manifest.status is SourceManifestStatus.COMPLETE
    assert manifest.record_count == 2
    assert manifest.licensing_status == "SYNTHETIC_ONLY"
    assert manifest.request_or_document_identity == (
        "https://query2.finance.yahoo.com/v8/finance/chart/SPY"
    )
    assert governed_version_roots == [ROOT]
    assert "secret" not in json.dumps(payload).casefold()


def test_manifest_rejects_invalid_state_time_and_identity(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    result = adapter.retrieve(history_request, StubClient([_page()]))
    values = adapter.build_synthetic_manifest(result, run_id="run-valid").model_dump(mode="python")

    invalid_cases: list[tuple[dict[str, object], str]] = [
        ({"record_count": None}, "requires record count"),
        ({"record_count": 0}, "requires records"),
        ({"byte_count": 0}, "requires content bytes"),
        ({"source_name": ""}, "at least 1 character"),
        ({"source_version": ""}, "at least 1 character"),
        ({"request_or_document_identity": ""}, "at least 1 character"),
        ({"retention_constraints": ("same", "same")}, "must be unique"),
        ({"retention_constraints": ("",)}, "bounded nonempty strings"),
        ({"run_id": "bad id"}, "identifier is invalid"),
        ({"created_at": datetime(2026, 8, 29, 21, 5)}, "timezone-aware"),
        ({"created_at": NOW.replace(hour=20)}, "creation time precedes"),
        ({"retrieval_started_at": NOW.replace(hour=22)}, "precedes retrieval start"),
        ({"coverage_start": NOW, "coverage_end": NOW.replace(hour=20)}, "precedes start"),
        ({"licensing_status": "UNKNOWN"}, "synthetic-only licensing"),
        (
            {"source_type": "VENDOR", "licensing_status": "SYNTHETIC_ONLY"},
            "requires a synthetic source",
        ),
        ({"request_or_document_identity": None}, "requires request identity"),
        ({"coverage_start": None}, "requires coverage"),
        ({"source_version": None}, "requires source versions"),
    ]
    for changes, message in invalid_cases:
        with pytest.raises(ValidationError, match=message):
            SourceManifest.model_validate({**values, **changes})

    partial = SourceManifest.model_validate(
        {**values, "status": SourceManifestStatus.PARTIAL, "record_count": None}
    )
    assert partial.record_count is None


def test_manifest_boundaries_revalidate_forged_partial_result_before_write(
    tmp_path: Path,
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    result = adapter.retrieve(history_request, StubClient([_page()]))
    partial_page = result.page.model_copy(update={"complete": False})
    forged = result.model_copy(update={"page": partial_page})

    with pytest.raises(SourceResponseError, match="complete-publication validation"):
        adapter.build_synthetic_manifest(forged, run_id="run-forged-partial")

    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    write_called = False

    def forbidden_write(_payload_bytes: bytes, *, suffix: str = ".json") -> StoredPayload:
        del suffix
        nonlocal write_called
        write_called = True
        raise AssertionError("partial result reached immutable storage")

    monkeypatch.setattr(store, "write", forbidden_write)
    with pytest.raises(SourceResponseError, match="complete-publication validation"):
        adapter.publish_synthetic(forged, store, run_id="run-forged-partial")
    assert write_called is False


def test_manifest_boundary_rejects_every_adapter_result_cross_field_forgery(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    result = adapter.retrieve(history_request, StubClient([_page()]))
    wrong_symbol = result.parsed.model_copy(update={"symbol": "XLK"})
    out_of_range_record = result.parsed.records[0].model_copy(
        update={"session_date": history_request.end}
    )
    out_of_range = result.parsed.model_copy(
        update={"records": (out_of_range_record, *result.parsed.records[1:])}
    )
    for forged in (
        result.model_copy(update={"content_sha256": "0" * 64}),
        result.model_copy(update={"parsed": wrong_symbol}),
        result.model_copy(update={"parsed": out_of_range}),
        result.model_copy(update={"safe_request_identity": ""}),
    ):
        with pytest.raises(SourceResponseError, match="complete-publication validation"):
            adapter.build_synthetic_manifest(forged, run_id="run-forged-cross-field")


@pytest.mark.parametrize(
    ("page", "error"),
    [
        (_page(complete=False), SourcePartialResponseError),
        (_page(content_type="text/html"), SourceResponseError),
        (
            _page(final_url="https://evil.example/v8/finance/chart/SPY"),
            SourceResponseError,
        ),
        (
            _page(request_identity="https://evil.example/v8/finance/chart/SPY"),
            SourceResponseError,
        ),
        (_page(payload=_payload(symbol="XLK")), SourceResponseError),
    ],
)
def test_adapter_rejects_partial_content_redirect_and_symbol_mismatch(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    page: ProviderPage,
    error: type[Exception],
) -> None:
    with pytest.raises(error):
        adapter.retrieve(history_request, StubClient([page]))


def test_adapter_rejects_out_of_range_and_oversized_content(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    outside = json.loads(_payload())["rows"][0]
    outside["Date"] = "2026-08-29"
    with pytest.raises(SourceResponseError, match="date range"):
        adapter.retrieve(history_request, StubClient([_page(payload=_payload(rows=[outside]))]))

    oversized_settings = load_settings(
        environment={},
        explicit={"source": {"max_response_bytes": 1024}},
    )
    oversized_adapter = YFinanceAdapter(
        oversized_settings.source,
        load_yfinance_mapping(ROOT),
    )
    with pytest.raises(SourceResponseError, match="size bound"):
        oversized_adapter.retrieve(
            history_request,
            StubClient([_page(payload=b"{" + (b" " * 1024) + b"}")]),
        )


def test_adapter_rejects_live_mode_before_client_call(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    client = StubClient([_page()], mode=SourceClientMode.LIVE)
    with pytest.raises(SourceAccessNotAuthorizedError, match="prohibits live"):
        adapter.retrieve(history_request, client)
    assert client.calls == []


@pytest.mark.parametrize("client_kind", ["missing", "hostile"])
def test_adapter_normalizes_missing_or_hostile_client_mode_without_leak(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    client_kind: str,
) -> None:
    sentinel = "SECRET_MODE_SENTINEL_MUST_NOT_LEAK"

    class MissingModeClient:
        fetch_called = False

        def fetch_page(self, request: HistoryRequest, cursor: str | None) -> ProviderPage:
            del request, cursor
            self.fetch_called = True
            raise AssertionError("missing mode reached fetch")

    class HostileModeClient(MissingModeClient):
        @property
        def mode(self) -> SourceClientMode:
            raise RuntimeError(sentinel)

    client = MissingModeClient() if client_kind == "missing" else HostileModeClient()
    with pytest.raises(SourceAccessNotAuthorizedError, match="prohibits live") as raised:
        adapter.retrieve(history_request, cast(StubClient, client))

    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered
    assert client.fetch_called is False


def test_adapter_constructor_revalidates_forged_settings_and_mapping() -> None:
    settings = load_settings(environment={})
    mapping = load_yfinance_mapping(ROOT)
    forged_settings = settings.source.model_copy(update={"network_enabled": 1})
    forged_mapping = mapping.model_copy(update={"fields": ()})

    with pytest.raises(SourceConfigurationError, match="settings or mapping are invalid"):
        YFinanceAdapter(forged_settings, mapping)
    with pytest.raises(SourceConfigurationError, match="settings or mapping are invalid"):
        YFinanceAdapter(settings.source, forged_mapping)


def test_adapter_unconditionally_rejects_live_mode_after_settings_tamper(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    forged_settings = load_settings(environment={}).source.model_copy(
        update={"network_enabled": True}
    )
    monkeypatch.setattr(adapter, "_settings", forged_settings)
    client = StubClient([_page()], mode=SourceClientMode.LIVE)

    with pytest.raises(SourceAccessNotAuthorizedError, match="prohibits live"):
        adapter.retrieve(history_request, client)
    assert client.calls == []


def test_adapter_revalidates_forged_request_before_client_call(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    forged_request = history_request.model_copy(update={"symbol": "AAPL"})
    client = StubClient([_page()])

    with pytest.raises(SourceRequestError, match="history request is invalid"):
        adapter.retrieve(forged_request, client)
    assert client.calls == []

    forged_dates = history_request.model_copy(update={"start": "2026-08-26"})
    date_client = StubClient([_page()])
    with pytest.raises(SourceRequestError, match="history request is invalid"):
        adapter.retrieve(forged_dates, date_client)
    assert date_client.calls == []


@pytest.mark.parametrize(
    "update",
    [
        {"retrieval_time": NOW.replace(hour=20)},
        {"retrieval_time": NOW.isoformat()},
        {"retrieval_time": 1_788_038_700},
        {"complete": 1},
        {"payload": "not-bytes"},
    ],
)
def test_adapter_revalidates_provider_page_returned_by_client(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    update: dict[str, object],
) -> None:
    forged_page = _page().model_copy(update=update)
    client = StubClient([forged_page])

    with pytest.raises(SourceResponseError, match="trust-boundary validation"):
        adapter.retrieve(history_request, client)
    assert client.calls == [None]


def test_provider_page_revalidation_suppresses_warning_and_secret_content(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    recwarn: pytest.WarningsRecorder,
    capsys: pytest.CaptureFixture[str],
) -> None:
    sentinel = "SECRET_SENTINEL_MUST_NOT_LEAK"
    forged_page = _page().model_copy(update={"payload": f"token={sentinel}"})

    with pytest.raises(SourceResponseError, match="trust-boundary validation") as raised:
        adapter.retrieve(history_request, StubClient([forged_page]))

    captured = capsys.readouterr()
    assert len(recwarn) == 0
    assert sentinel not in str(raised.value)
    assert sentinel not in captured.out
    assert sentinel not in captured.err


def test_adapter_rechecks_client_mode_immediately_before_fetch(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    class ModeChangingClient:
        def __init__(self) -> None:
            self.mode_reads = 0
            self.fetch_called = False
            self._mode = SourceClientMode.SYNTHETIC_TEST

        @property
        def mode(self) -> SourceClientMode:
            self.mode_reads += 1
            if self.mode_reads == 1:
                return SourceClientMode.SYNTHETIC_TEST
            return SourceClientMode.LIVE

        @mode.setter
        def mode(self, value: SourceClientMode) -> None:
            self._mode = value

        def fetch_page(self, request: HistoryRequest, cursor: str | None) -> ProviderPage:
            del request, cursor
            self.fetch_called = True
            raise AssertionError("changed client mode reached fetch")

    client = ModeChangingClient()
    with pytest.raises(SourceAccessNotAuthorizedError, match="prohibits live"):
        adapter.retrieve(history_request, client)
    assert client.mode_reads == 2
    assert client.fetch_called is False


def test_adapter_rejects_mapping_mismatch_and_multiple_pages(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = load_settings(environment={})
    mismatched = load_yfinance_mapping(ROOT).model_copy(
        update={"mapping_version": "mrie.yfinance.v2"}
    )
    with pytest.raises(SourceConfigurationError, match="settings or mapping are invalid"):
        YFinanceAdapter(settings.source, mismatched)

    monkeypatch.setattr(adapter_module, "collect_pages", lambda *args, **kwargs: (_page(), _page()))
    with pytest.raises(SourceResponseError, match="exactly one"):
        adapter.retrieve(history_request, StubClient([]))


def test_publication_boundary_rejects_content_identity_and_payload_forgery(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    result = adapter.retrieve(history_request, StubClient([_page()]))

    bad_content_type = result.model_copy(
        update={"page": result.page.model_copy(update={"content_type": "text/html"})}
    )
    with pytest.raises(SourceResponseError, match="content type"):
        adapter.build_synthetic_manifest(bad_content_type, run_id="run-bad-content")

    bad_identity = result.model_copy(
        update={"safe_request_identity": "https://query1.finance.yahoo.com/v8/finance/chart/XLK"}
    )
    with pytest.raises(SourceResponseError, match="not canonical"):
        adapter.build_synthetic_manifest(bad_identity, run_id="run-bad-identity")

    changed_record = result.parsed.records[0].model_copy(update={"open": Decimal("651.13")})
    changed_parsed = result.parsed.model_copy(
        update={"records": (changed_record, *result.parsed.records[1:])}
    )
    bad_parsed = result.model_copy(update={"parsed": changed_parsed})
    with pytest.raises(SourceResponseError, match="exact provider payload"):
        adapter.build_synthetic_manifest(bad_parsed, run_id="run-bad-payload")

    bad_complete = result.model_copy(
        update={"page": result.page.model_copy(update={"complete": 1})}
    )
    with pytest.raises(SourceResponseError, match="complete-publication validation"):
        adapter.build_synthetic_manifest(bad_complete, run_id="run-bad-complete")

    oversized_settings = load_settings(
        environment={},
        explicit={"source": {"max_response_bytes": 1024}},
    )
    oversized_adapter = YFinanceAdapter(
        oversized_settings.source,
        load_yfinance_mapping(ROOT),
    )
    oversized_payload = b"x" * 1025
    oversized_page = result.page.model_copy(update={"payload": oversized_payload})
    oversized_result = result.model_copy(
        update={
            "page": oversized_page,
            "content_sha256": hashlib.sha256(oversized_payload).hexdigest().upper(),
        }
    )
    with pytest.raises(SourceResponseError, match="size bound"):
        oversized_adapter.build_synthetic_manifest(
            oversized_result,
            run_id="run-oversized-payload",
        )


def test_installed_version_failures_are_typed(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(_name: str) -> str:
        raise PackageNotFoundError

    monkeypatch.setattr(adapter_module, "version", missing)
    with pytest.raises(SourceConfigurationError, match="not installed"):
        installed_yfinance_version()

    monkeypatch.setattr(adapter_module, "version", lambda _name: "2.0.0")
    with pytest.raises(SourceConfigurationError, match="exact locked version"):
        installed_yfinance_version()


@pytest.mark.parametrize("failure_type", [OSError, UnicodeError, ValueError, AttributeError])
def test_rootless_installed_version_normalizes_metadata_failures_without_leak(
    monkeypatch: pytest.MonkeyPatch,
    failure_type: type[Exception],
) -> None:
    sentinel = "SECRET_METADATA_SENTINEL_MUST_NOT_LEAK"

    def fail_version(_name: str) -> str:
        raise failure_type(sentinel)

    monkeypatch.setattr(adapter_module, "version", fail_version)
    with pytest.raises(SourceConfigurationError, match="could not be read safely") as raised:
        installed_yfinance_version()

    rendered = "".join(traceback.format_exception(raised.type, raised.value, raised.tb))
    assert sentinel not in rendered
    assert raised.value.__cause__ is None


def test_rootless_installed_version_rejects_hostile_string_subclass_without_comparison(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentinel = "SECRET_VERSION_COMPARE_SENTINEL_MUST_NOT_LEAK"

    class HostileStr(str):
        def __ne__(self, other: object) -> bool:
            del other
            raise RuntimeError(sentinel)

    monkeypatch.setattr(adapter_module, "version", lambda _name: HostileStr("1.7.0"))
    with pytest.raises(SourceConfigurationError, match="exact locked version") as raised:
        installed_yfinance_version()
    assert sentinel not in str(raised.value)


def test_governed_installed_version_reads_unique_project_metadata(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    metadata = root / ".venv/Lib/site-packages/yfinance-1.7.0.dist-info/METADATA"
    metadata.parent.mkdir(parents=True)
    metadata.write_text("Name: yfinance\nVersion: 1.7.0\n\n", encoding="utf-8")
    assert installed_yfinance_version(root) == "1.7.0"

    metadata.write_text("Name: yfinance\n\n", encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match="malformed"):
        installed_yfinance_version(root)


def test_governed_installed_version_rejects_missing_ambiguous_and_unsafe_metadata(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    site_packages = root / ".venv/Lib/site-packages"
    site_packages.mkdir(parents=True)
    with pytest.raises(SourceConfigurationError, match="missing or ambiguous"):
        installed_yfinance_version(root)

    unsafe_distribution = site_packages / "yfinance-1.7.0.dist-info"
    unsafe_distribution.write_text("not a directory\n", encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match="metadata path is unsafe"):
        installed_yfinance_version(root)


@pytest.mark.parametrize(
    "directory_name",
    ["yfinance-1.7.1.dist-info", "YFinance-1.7.0.dist-info"],
)
def test_governed_installed_version_requires_exact_metadata_directory_name(
    tmp_path: Path,
    directory_name: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    metadata = root / ".venv/Lib/site-packages" / directory_name / "METADATA"
    metadata.parent.mkdir(parents=True)
    metadata.write_text("Name: yfinance\nVersion: 1.7.0\n\n", encoding="utf-8")
    with pytest.raises(SourceConfigurationError, match="exact locked yfinance metadata"):
        installed_yfinance_version(root)


def test_governed_installed_version_rejects_ambiguous_distribution_metadata(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    site_packages = root / ".venv/Lib/site-packages"
    for directory_name, version_value in (
        ("yfinance-1.7.0.dist-info", "1.7.0"),
        ("yfinance-1.7.1.dist-info", "1.7.1"),
    ):
        metadata = site_packages / directory_name / "METADATA"
        metadata.parent.mkdir(parents=True, exist_ok=True)
        metadata.write_text(
            f"Name: yfinance\nVersion: {version_value}\n\n",
            encoding="utf-8",
        )

    with pytest.raises(SourceConfigurationError, match="missing or ambiguous"):
        installed_yfinance_version(root)


@pytest.mark.parametrize(
    ("metadata_content", "message"),
    [
        ("Name: yfinance\nVersion: 1.7.1\n\n", "exact locked version"),
        ("Name: yfinance\nVersion: 1.7.not-a-version\n\n", "exact locked version"),
        (
            "Name: yfinance\nVersion: 1.7.0\nVersion: 1.7.1\n\n",
            "malformed",
        ),
        ("Name: yfinance\nVersion: 1.7.0\nNot-A-Header\n", "malformed"),
    ],
)
def test_governed_installed_version_rejects_inexact_or_malformed_version_metadata(
    tmp_path: Path,
    metadata_content: str,
    message: str,
) -> None:
    root = create_governed_root(tmp_path / "project")
    metadata = root / ".venv/Lib/site-packages/yfinance-1.7.0.dist-info/METADATA"
    metadata.parent.mkdir(parents=True)
    metadata.write_text(metadata_content, encoding="utf-8")

    with pytest.raises(SourceConfigurationError, match=message):
        installed_yfinance_version(root)


def test_governed_installed_version_rejects_inventory_change_during_metadata_read(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    site_packages = root / ".venv/Lib/site-packages"
    metadata = site_packages / "yfinance-1.7.0.dist-info/METADATA"
    metadata.parent.mkdir(parents=True)
    metadata.write_text("Name: yfinance\nVersion: 1.7.0\n\n", encoding="utf-8")
    real_safe_read_text = governed_safe_read_text

    def mutate_inventory_during_read(path: Path, governed_root: Path) -> str:
        content = real_safe_read_text(path, governed_root)
        (site_packages / "yfinance-1.7.1.dist-info").mkdir()
        return content

    monkeypatch.setattr(adapter_module, "safe_read_text", mutate_inventory_during_read)
    with pytest.raises(SourceConfigurationError, match="could not be read safely"):
        installed_yfinance_version(root)


def test_governed_installed_version_rejects_hardlinked_metadata_without_leak(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    metadata = root / ".venv/Lib/site-packages/yfinance-1.7.0.dist-info/METADATA"
    metadata.parent.mkdir(parents=True)
    sentinel = "EXTERNAL_METADATA_SENTINEL_b7e2"
    external = tmp_path / "external-METADATA"
    external.write_text(
        f"Name: yfinance\nVersion: 1.7.0\nX-Sentinel: {sentinel}\n\n",
        encoding="utf-8",
    )
    os.link(external, metadata)

    with pytest.raises(SourceConfigurationError) as raised:
        installed_yfinance_version(root)
    assert sentinel not in str(raised.value)


def test_adapter_retries_synthetic_throttle_without_leaking(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    client = StubClient([ProviderRequestFailure(ProviderFailureKind.THROTTLED), _page()])
    delays: list[float] = []
    result = adapter.retrieve(history_request, client, sleep=delays.append)
    assert result.parsed.symbol == "SPY"
    assert client.calls == [None, None]
    assert delays == [1.0]


def test_immutable_store_is_idempotent_and_corrections_append(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    first = store.write(_payload())
    repeated = store.write(_payload())
    corrected = store.write(_payload(rows=json.loads(_payload())["rows"][:1]))
    assert first.created is True
    assert repeated.created is False
    assert repeated.path == first.path
    assert corrected.created is True
    assert corrected.path != first.path
    assert first.path.read_bytes() == _payload()


def test_immutable_store_rejects_external_path_and_bad_suffix(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    with pytest.raises(ImmutableWriteError):
        ImmutablePayloadStore(root, tmp_path / "outside")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    with pytest.raises(ImmutableWriteError, match="suffix"):
        store.write(b"synthetic", suffix=".exe")


def test_immutable_store_rejects_collision_and_same_handle_verification_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    payload = b"synthetic"
    digest = hashlib.sha256(payload).hexdigest().upper()
    target = root / "data/raw/yahoo/sha256" / digest[:2] / f"{digest}.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"collision")
    with pytest.raises(ImmutableWriteError, match="collision"):
        store.write(payload)

    target.unlink()
    monkeypatch.setattr(
        storage_module,
        "safe_write_new_bytes",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            GovernedFileError("forced same-handle verification failure")
        ),
    )
    with pytest.raises(ImmutableWriteError, match="Cannot publish"):
        store.write(payload)


@pytest.mark.parametrize("raced_payload", [b"synthetic", b"different"])
def test_immutable_store_handles_create_race(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    raced_payload: bytes,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")

    def create_then_race(target: Path, _payload_bytes: bytes, _root: Path) -> Path:
        target.write_bytes(raced_payload)
        raise FileExistsError

    monkeypatch.setattr(storage_module, "safe_write_new_bytes", create_then_race)
    if raced_payload == b"synthetic":
        result = store.write(b"synthetic")
        assert result.created is False
    else:
        with pytest.raises(ImmutableWriteError, match="changed during publication"):
            store.write(b"synthetic")


def test_immutable_store_normalizes_governed_write_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")

    def fail_write(*_args: object, **_kwargs: object) -> Path:
        raise GovernedFileError("synthetic governed failure")

    monkeypatch.setattr(storage_module, "safe_write_new_bytes", fail_write)
    with pytest.raises(ImmutableWriteError, match="Cannot publish"):
        store.write(b"synthetic")


def test_adapter_publishes_only_complete_synthetic_content(
    tmp_path: Path,
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    result = adapter.retrieve(history_request, StubClient([_page()]))
    stored, manifest = adapter.publish_synthetic(result, store, run_id="run-synthetic-1")
    assert stored.content_sha256 == manifest.content_sha256
    assert stored.byte_count == manifest.byte_count
    assert stored.path.is_file()


def test_adapter_rejects_manifest_storage_hash_mismatch(
    adapter: YFinanceAdapter,
    history_request: HistoryRequest,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    store = ImmutablePayloadStore(root, root / "data/raw/yahoo")
    result = adapter.retrieve(history_request, StubClient([_page()]))
    monkeypatch.setattr(
        store,
        "write",
        lambda _payload: StoredPayload(root / "wrong", "0" * 64, 1, True),
    )
    with pytest.raises(SourceResponseError, match="does not match"):
        adapter.publish_synthetic(result, store, run_id="run-mismatch")


def test_installed_yfinance_version_matches_mapping_without_importing_client() -> None:
    assert installed_yfinance_version() == "1.7.0"
