"""Focused adversarial tests for strict offline Yahoo chart-v8 validation."""

from __future__ import annotations

import copy
import json
import traceback
from dataclasses import FrozenInstanceError
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

import mrie.sources.yahoo_chart as yahoo_chart_module
from mrie.sources.models import HistoryRequest, ParsedHistory, SourceRecord
from mrie.sources.yahoo_chart import YahooChartValidationError, validate_yahoo_chart_v8

FIRST_TIMESTAMP = int(datetime(2026, 8, 27, 13, 30, tzinfo=UTC).timestamp())
SECOND_TIMESTAMP = int(datetime(2026, 8, 28, 13, 30, tzinfo=UTC).timestamp())
OUTSIDE_TIMESTAMP = int(datetime(2026, 8, 26, 13, 30, tzinfo=UTC).timestamp())


def _request() -> HistoryRequest:
    return HistoryRequest(symbol="SPY", start=date(2026, 8, 26), end=date(2026, 8, 29))


def _records(
    *,
    first_split: Decimal = Decimal(0),
    first_capital_gain: Decimal | None = Decimal(0),
    second_dividend: Decimal = Decimal("0.25"),
) -> tuple[SourceRecord, SourceRecord]:
    return (
        SourceRecord(
            session_date=date(2026, 8, 27),
            open=Decimal("10"),
            high=Decimal("12"),
            low=Decimal("9"),
            close=Decimal("11"),
            adjusted_close=Decimal("10.5"),
            volume=100,
            split_factor=first_split,
            capital_gains=first_capital_gain,
        ),
        SourceRecord(
            session_date=date(2026, 8, 28),
            open=Decimal("11"),
            high=Decimal("13"),
            low=Decimal("10"),
            close=Decimal("12"),
            adjusted_close=Decimal("11.5"),
            volume=200,
            cash_distribution=second_dividend,
            capital_gains=Decimal(0),
        ),
    )


def _parsed(**changes: object) -> ParsedHistory:
    values: dict[str, object] = {
        "symbol": "SPY",
        "history_basis": "LATEST_REVISED_HISTORY",
        "records": _records(),
        **changes,
    }
    return ParsedHistory.model_validate(values)


def _document() -> dict[str, object]:
    return {
        "chart": {
            "result": [
                {
                    "meta": {
                        "symbol": "SPY",
                        "currency": "USD",
                        "instrumentType": "ETF",
                        "exchangeTimezoneName": "America/New_York",
                        "dataGranularity": "1d",
                    },
                    "timestamp": [FIRST_TIMESTAMP, SECOND_TIMESTAMP],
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
                            str(SECOND_TIMESTAMP): {
                                "amount": 0.25,
                                "date": SECOND_TIMESTAMP,
                                "formatted_date": "2026-08-28",
                            }
                        }
                    },
                }
            ],
            "error": None,
        }
    }


def _payload(document: dict[str, object] | None = None) -> bytes:
    return json.dumps(
        _document() if document is None else document,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _result(document: dict[str, object]) -> dict[str, object]:
    chart = document["chart"]
    assert type(chart) is dict
    results = chart["result"]
    assert type(results) is list and len(results) == 1
    result = results[0]
    assert type(result) is dict
    return result


def test_chart_validator_returns_only_frozen_typed_metadata() -> None:
    payload = _payload()
    metadata = validate_yahoo_chart_v8(payload, _request(), _parsed())

    assert metadata.schema_version == "mrie.yahoo_chart_v8_metadata.v1"
    assert metadata.symbol == "SPY"
    assert metadata.currency == "USD"
    assert metadata.instrument_type == "ETF"
    assert metadata.exchange_timezone == "America/New_York"
    assert metadata.interval == "1d"
    assert metadata.session_dates == (date(2026, 8, 27), date(2026, 8, 28))
    assert metadata.first_timestamp == FIRST_TIMESTAMP
    assert metadata.last_timestamp == SECOND_TIMESTAMP
    assert metadata.record_count == 2
    assert metadata.dividend_event_count == 1
    assert metadata.split_event_count == metadata.capital_gain_event_count == 0
    assert metadata.byte_count == len(payload)
    assert len(metadata.content_sha256) == 64
    assert not hasattr(metadata, "payload")
    with pytest.raises(FrozenInstanceError):
        metadata.__setattr__("symbol", "XLK")


@pytest.mark.parametrize(
    "payload",
    [
        b'{"chart":{"result":[],"result":[],"error":null}}',
        _payload().replace(b'"open":[10.0,11.0]', b'"open":[NaN,11.0]'),
        _payload().replace(b'"open":[10.0,11.0]', b'"open":[Infinity,11.0]'),
        _payload().replace(b'"open":[10.0,11.0]', b'"open":[1e999,11.0]'),
    ],
)
def test_chart_validator_rejects_duplicate_keys_and_nonfinite_numbers(payload: bytes) -> None:
    with pytest.raises(YahooChartValidationError):
        validate_yahoo_chart_v8(payload, _request(), _parsed())


@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (b"", "invalid byte size"),
        (b"[]", "root must be an object"),
        (b'{"chart":[]}', "envelope must be an object"),
        (b'{"chart":{"result":{},"error":null}}', "results must be an array"),
        (b'{"chart":{"result":[],"error":null},"extra":null}', "top-level schema"),
    ],
)
def test_chart_validator_rejects_payload_and_envelope_shape(
    payload: bytes,
    message: str,
) -> None:
    with pytest.raises(YahooChartValidationError, match=message):
        validate_yahoo_chart_v8(payload, _request(), _parsed())


def test_chart_validator_contains_structural_and_unexpected_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = _payload()

    def exhaust_decoder(*_args: object, **_kwargs: object) -> object:
        raise MemoryError("synthetic decoder exhaustion")

    monkeypatch.setattr(json, "loads", exhaust_decoder)
    with pytest.raises(YahooChartValidationError, match="structural limits"):
        validate_yahoo_chart_v8(payload, _request(), _parsed())

    monkeypatch.undo()

    def unexpected_failure(*_args: object, **_kwargs: object) -> object:
        raise RuntimeError("SECRET_SYNTHETIC_INTERNAL_FAILURE")

    monkeypatch.setattr(yahoo_chart_module, "_validate_chart", unexpected_failure)
    with pytest.raises(YahooChartValidationError, match="failed validation") as raised:
        validate_yahoo_chart_v8(payload, _request(), _parsed())
    assert "SECRET_SYNTHETIC_INTERNAL_FAILURE" not in str(raised.value)


@pytest.mark.parametrize("result_count", [0, 2])
def test_chart_validator_requires_exactly_one_result(result_count: int) -> None:
    document = _document()
    chart = document["chart"]
    assert type(chart) is dict
    original = chart["result"]
    assert type(original) is list
    chart["result"] = [] if result_count == 0 else [original[0], copy.deepcopy(original[0])]
    with pytest.raises(YahooChartValidationError, match="exactly one result"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_provider_error_without_leaking_it() -> None:
    sentinel = "SECRET_PROVIDER_ERROR_MUST_NOT_LEAK"
    document = _document()
    chart = document["chart"]
    assert type(chart) is dict
    chart["error"] = {"code": "Bad Request", "description": sentinel}
    with pytest.raises(YahooChartValidationError) as raised:
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())
    assert sentinel not in str(raised.value)
    assert sentinel not in "".join(traceback.format_exception(raised.type, raised.value, raised.tb))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("symbol", "XLK"),
        ("currency", "EUR"),
        ("instrumentType", "EQUITY"),
        ("exchangeTimezoneName", "UTC"),
        ("dataGranularity", "1h"),
        ("symbol", 1),
    ],
)
def test_chart_validator_requires_exact_provider_identity(field: str, value: object) -> None:
    document = _document()
    meta = _result(document)["meta"]
    assert type(meta) is dict
    meta[field] = value
    with pytest.raises(YahooChartValidationError, match="metadata identity"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


@pytest.mark.parametrize("timestamps", [[SECOND_TIMESTAMP, FIRST_TIMESTAMP], [FIRST_TIMESTAMP] * 2])
def test_chart_validator_rejects_unsorted_or_duplicate_timestamps(
    timestamps: list[int],
) -> None:
    document = _document()
    _result(document)["timestamp"] = timestamps
    with pytest.raises(YahooChartValidationError, match="sorted and unique"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_timestamp_outside_request() -> None:
    document = _document()
    outside = int(datetime(2026, 8, 29, 13, 30, tzinfo=UTC).timestamp())
    _result(document)["timestamp"] = [FIRST_TIMESTAMP, outside]
    with pytest.raises(YahooChartValidationError, match="requested window"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


@pytest.mark.parametrize(
    ("timestamps", "message"),
    [
        ([], "timestamps are empty"),
        ([0, SECOND_TIMESTAMP], "positive integer timestamp"),
        (["1", SECOND_TIMESTAMP], "positive integer timestamp"),
        ([10**100, SECOND_TIMESTAMP], "outside timestamp bounds"),
        ([FIRST_TIMESTAMP, FIRST_TIMESTAMP + 60], "duplicate session dates"),
    ],
)
def test_chart_validator_rejects_timestamp_type_bounds_and_session_aliases(
    timestamps: list[object],
    message: str,
) -> None:
    document = _document()
    _result(document)["timestamp"] = timestamps
    with pytest.raises(YahooChartValidationError, match=message):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


@pytest.mark.parametrize(
    ("field", "values", "message"),
    [
        ("open", [10.0], "timestamp-aligned"),
        ("high", [None, 13.0], "must be numeric"),
        ("close", [0.0, 12.0], "must be positive"),
        ("volume", [100.5, 200], "integral nonnegative"),
        ("high", [10.0, 13.0], "below an OHLC"),
        ("low", [12.0, 10.0], "above an OHLC"),
    ],
)
def test_chart_validator_rejects_invalid_or_misaligned_quote_values(
    field: str,
    values: list[object],
    message: str,
) -> None:
    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    quotes = indicators["quote"]
    assert type(quotes) is list and type(quotes[0]) is dict
    quotes[0][field] = values
    with pytest.raises(YahooChartValidationError, match=message):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_requires_all_exact_indicator_arrays() -> None:
    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    quotes = indicators["quote"]
    assert type(quotes) is list and type(quotes[0]) is dict
    del quotes[0]["open"]
    with pytest.raises(YahooChartValidationError, match="price-field schema"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    indicators["adjclose"] = [{"adjclose": [10.5, None]}]
    with pytest.raises(YahooChartValidationError, match="must be numeric"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_indicator_container_and_cardinality_drift() -> None:
    document = _document()
    _result(document)["indicators"] = []
    with pytest.raises(YahooChartValidationError, match="indicators must be an object"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    del indicators["adjclose"]
    with pytest.raises(YahooChartValidationError, match="indicator schema"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    indicators["quote"] = []
    with pytest.raises(YahooChartValidationError, match="requires one quote"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    indicators["quote"] = {}
    with pytest.raises(YahooChartValidationError, match="quote indicators must be an array"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_accepts_integral_json_price_values() -> None:
    document = _document()
    indicators = _result(document)["indicators"]
    assert type(indicators) is dict
    quotes = indicators["quote"]
    assert type(quotes) is list and type(quotes[0]) is dict
    quotes[0]["open"] = [10, 11]

    metadata = validate_yahoo_chart_v8(_payload(document), _request(), _parsed())
    assert metadata.record_count == 2


def test_chart_validator_cross_checks_dates_and_ohlcv_against_parsed_history() -> None:
    changed = list(_records())
    changed[0] = SourceRecord(
        session_date=date(2026, 8, 27),
        open=Decimal("10.25"),
        high=Decimal("12"),
        low=Decimal("9"),
        close=Decimal("11"),
        adjusted_close=Decimal("10.5"),
        volume=100,
        capital_gains=Decimal(0),
    )
    with pytest.raises(YahooChartValidationError, match="numeric values disagree"):
        validate_yahoo_chart_v8(_payload(), _request(), _parsed(records=tuple(changed)))

    changed[0] = changed[0].model_copy(update={"session_date": date(2026, 8, 26)})
    with pytest.raises(YahooChartValidationError, match="session dates disagree"):
        validate_yahoo_chart_v8(_payload(), _request(), _parsed(records=tuple(changed)))


def test_chart_validator_detects_missing_or_contradictory_dividends() -> None:
    document = _document()
    del _result(document)["events"]
    with pytest.raises(YahooChartValidationError, match="dividends disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    dividends = events["dividends"]
    assert type(dividends) is dict
    event = dividends[str(SECOND_TIMESTAMP)]
    assert type(event) is dict
    event["amount"] = 0.5
    with pytest.raises(YahooChartValidationError, match="dividends disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_detects_split_and_capital_gain_contradictions() -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["splits"] = {
        str(FIRST_TIMESTAMP): {
            "date": FIRST_TIMESTAMP,
            "numerator": 2.0,
            "denominator": 1.0,
            "splitRatio": "2:1",
        }
    }
    with pytest.raises(YahooChartValidationError, match="splits disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["capitalGains"] = {str(FIRST_TIMESTAMP): {"date": FIRST_TIMESTAMP, "amount": 0.1}}
    with pytest.raises(YahooChartValidationError, match="capital gains disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_accepts_matching_split_and_capital_gain_actions() -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["splits"] = {
        str(FIRST_TIMESTAMP): {
            "date": FIRST_TIMESTAMP,
            "numerator": 2.0,
            "denominator": 1.0,
            "splitRatio": "2:1",
        }
    }
    events["capitalGains"] = {str(FIRST_TIMESTAMP): {"date": FIRST_TIMESTAMP, "amount": 0.1}}
    parsed = _parsed(
        records=_records(
            first_split=Decimal(2),
            first_capital_gain=Decimal("0.1"),
        )
    )
    metadata = validate_yahoo_chart_v8(_payload(document), _request(), parsed)
    assert metadata.split_event_count == metadata.capital_gain_event_count == 1


def test_chart_validator_rejects_action_timestamp_or_schema_drift() -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    dividends = events["dividends"]
    assert type(dividends) is dict
    event = dividends[str(SECOND_TIMESTAMP)]
    assert type(event) is dict
    event["date"] = FIRST_TIMESTAMP
    with pytest.raises(YahooChartValidationError, match="timestamps disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["unexpected"] = {}
    with pytest.raises(YahooChartValidationError, match="action schema"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_action_identity_and_collection_type() -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["dividends"] = {"01": {"amount": 0.25, "date": 1}}
    with pytest.raises(YahooChartValidationError, match="action identity"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())

    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["capitalGains"] = []
    with pytest.raises(YahooChartValidationError, match="action collection must be an object"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


@pytest.mark.parametrize("ratio", [2, "2", "bad:1", "0:1", "NaN:1"])
def test_chart_validator_rejects_invalid_split_ratios(ratio: object) -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["splits"] = {
        str(FIRST_TIMESTAMP): {
            "date": FIRST_TIMESTAMP,
            "numerator": 2,
            "denominator": 1,
            "splitRatio": ratio,
        }
    }
    with pytest.raises(YahooChartValidationError, match="split ratio is invalid"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_split_representation_disagreement() -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events["splits"] = {
        str(FIRST_TIMESTAMP): {
            "date": FIRST_TIMESTAMP,
            "numerator": 2,
            "denominator": 1,
            "splitRatio": "3:1",
        }
    }
    with pytest.raises(YahooChartValidationError, match="split representations disagree"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


@pytest.mark.parametrize(
    ("action", "event"),
    [
        ("dividends", {"date": OUTSIDE_TIMESTAMP, "amount": 0.1}),
        (
            "splits",
            {
                "date": OUTSIDE_TIMESTAMP,
                "numerator": 2,
                "denominator": 1,
                "splitRatio": "2:1",
            },
        ),
        ("capitalGains", {"date": OUTSIDE_TIMESTAMP, "amount": 0.1}),
    ],
)
def test_chart_validator_rejects_actions_outside_returned_sessions(
    action: str,
    event: dict[str, object],
) -> None:
    document = _document()
    events = _result(document)["events"]
    assert type(events) is dict
    events[action] = {str(OUTSIDE_TIMESTAMP): event}
    with pytest.raises(YahooChartValidationError, match="action is outside returned sessions"):
        validate_yahoo_chart_v8(_payload(document), _request(), _parsed())


def test_chart_validator_rejects_unreported_nonzero_capital_gain() -> None:
    parsed = _parsed(records=_records(first_capital_gain=Decimal("0.1")))
    with pytest.raises(YahooChartValidationError, match="capital gains disagree"):
        validate_yahoo_chart_v8(_payload(), _request(), parsed)


def test_chart_validator_revalidates_forged_models() -> None:
    forged_request = _request().model_copy(update={"symbol": "AAPL"})
    with pytest.raises(YahooChartValidationError, match="models are invalid"):
        validate_yahoo_chart_v8(_payload(), forged_request, _parsed())

    with pytest.raises(YahooChartValidationError, match="invalid types"):
        validate_yahoo_chart_v8(_payload(), object(), _parsed())

    with pytest.raises(YahooChartValidationError, match="symbols disagree"):
        validate_yahoo_chart_v8(_payload(), _request(), _parsed(symbol="XLK"))


def test_chart_validator_rejects_hostile_bytes_and_never_leaks_content() -> None:
    sentinel = "SECRET_RAW_PAYLOAD_MUST_NOT_LEAK"

    class HostileBytes(bytes):
        def decode(self, *_args: object, **_kwargs: object) -> str:
            raise AssertionError(sentinel)

    with pytest.raises(YahooChartValidationError, match="exact bytes") as hostile:
        validate_yahoo_chart_v8(HostileBytes(b"{}"), _request(), _parsed())
    assert sentinel not in "".join(
        traceback.format_exception(hostile.type, hostile.value, hostile.tb)
    )

    with pytest.raises(YahooChartValidationError) as malformed:
        validate_yahoo_chart_v8(
            ("{" + sentinel).encode(),
            _request(),
            _parsed(),
        )
    assert sentinel not in str(malformed.value)
    assert sentinel not in "".join(
        traceback.format_exception(malformed.type, malformed.value, malformed.tb)
    )


def test_parse_yahoo_chart_v8_reconstructs_validated_history() -> None:
    from mrie.sources.yahoo_chart import parse_yahoo_chart_v8

    parsed = parse_yahoo_chart_v8(_payload(), _request())
    expected = _parsed(records=_records(first_capital_gain=None))
    # Absent capital-gain events parse as None, which the validator treats as zero.
    assert parsed == expected.model_copy(
        update={
            "records": tuple(
                record.model_copy(update={"capital_gains": None}) for record in expected.records
            )
        }
    )
    assert validate_yahoo_chart_v8(_payload(), _request(), parsed).record_count == 2

    document = _document()
    result = _result(document)
    result["events"] = {
        "splits": {
            str(FIRST_TIMESTAMP): {
                "date": FIRST_TIMESTAMP,
                "numerator": 3,
                "denominator": 1,
                "splitRatio": "3:1",
            }
        },
        "capitalGains": {str(SECOND_TIMESTAMP): {"amount": 0.5, "date": SECOND_TIMESTAMP}},
    }
    with_actions = parse_yahoo_chart_v8(_payload(document), _request())
    assert with_actions.records[0].split_factor == Decimal(3)
    assert with_actions.records[0].capital_gains is None
    assert with_actions.records[1].capital_gains == Decimal("0.5")
    assert with_actions.records[1].cash_distribution == Decimal(0)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda result: result["indicators"]["quote"][0]["high"].__setitem__(0, 1.0),
        lambda result: result["indicators"]["quote"][0]["volume"].__setitem__(0, -1),
        lambda result: result["meta"].__setitem__("symbol", "QQQ"),
        lambda result: result.__setitem__("timestamp", [SECOND_TIMESTAMP, FIRST_TIMESTAMP]),
    ],
)
def test_parse_yahoo_chart_v8_rejects_invalid_documents(mutate: object) -> None:
    from mrie.sources.yahoo_chart import parse_yahoo_chart_v8

    document = _document()
    assert callable(mutate)
    mutate(_result(document))
    with pytest.raises(YahooChartValidationError):
        parse_yahoo_chart_v8(_payload(document), _request())
    with pytest.raises(YahooChartValidationError, match="exact bytes"):
        parse_yahoo_chart_v8("text", _request())
    with pytest.raises(YahooChartValidationError, match="invalid types"):
        parse_yahoo_chart_v8(_payload(), object())
    with pytest.raises(YahooChartValidationError, match="not strict JSON"):
        parse_yahoo_chart_v8(b"{not json", _request())


def test_parse_yahoo_chart_v8_never_leaks_unexpected_failures(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from mrie.sources.yahoo_chart import parse_yahoo_chart_v8

    def explode(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("provider content must not leak")

    monkeypatch.setattr(yahoo_chart_module, "_extract_actions", explode)
    with pytest.raises(YahooChartValidationError, match="failed parsing") as exc_info:
        parse_yahoo_chart_v8(_payload(), _request())
    assert "provider content" not in "".join(traceback.format_exception(exc_info.value))
