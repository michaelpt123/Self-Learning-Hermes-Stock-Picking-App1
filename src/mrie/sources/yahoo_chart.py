"""Strict offline validation and parsing of exact Yahoo chart-v8 response bytes."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from typing import Final
from zoneinfo import ZoneInfo

from pydantic import ValidationError
from pydantic_core import PydanticSerializationError

from mrie.errors import SourceSchemaError
from mrie.sources.models import HistoryRequest, ParsedHistory, SourceRecord

_EXPECTED_CURRENCY: Final = "USD"
_EXPECTED_INSTRUMENT_TYPE: Final = "ETF"
_EXPECTED_TIMEZONE: Final = "America/New_York"
_EXPECTED_INTERVAL: Final = "1d"
_EASTERN: Final = ZoneInfo(_EXPECTED_TIMEZONE)
_MAX_PAYLOAD_BYTES: Final = 25_000_000
_MAX_NUMERIC_DIGITS: Final = 128
_MAX_ABS_EXPLICIT_EXPONENT: Final = 128
_MIN_ADJUSTED_EXPONENT: Final = -128
_MAX_ADJUSTED_EXPONENT: Final = 128
_MIN_DECIMAL_TUPLE_EXPONENT: Final = -256
_MAX_DECIMAL_TUPLE_EXPONENT: Final = 128
_MAX_FRACTION_COMPONENT_BITS: Final = 1_024
_MAX_VOLUME: Final = (1 << 63) - 1
_EPOCH_KEY: Final[re.Pattern[str]] = re.compile(r"^(?:0|[1-9][0-9]{0,11})$")
_JSON_NUMBER: Final[re.Pattern[str]] = re.compile(
    r"^-?(?P<integer>0|[1-9][0-9]*)(?:\.(?P<fraction>[0-9]+))?"
    r"(?:[eE](?P<exponent>[+-]?[0-9]+))?$"
)
_SPLIT_COMPONENT: Final[re.Pattern[str]] = re.compile(
    r"^[+]?(?P<integer>0|[1-9][0-9]*)(?:\.(?P<fraction>[0-9]+))?"
    r"(?:[eE](?P<exponent>[+-]?[0-9]+))?$"
)
_QUOTE_FIELDS: Final[tuple[str, ...]] = ("open", "high", "low", "close", "volume")
_ACTION_FIELDS: Final[frozenset[str]] = frozenset({"dividends", "splits", "capitalGains"})


class YahooChartValidationError(SourceSchemaError):
    """Raised without embedding provider content when chart-v8 validation fails."""


class _DuplicateJsonKeyError(ValueError):
    pass


class _NumericBoundsError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class YahooChartV8Metadata:
    """Immutable, content-free identity of one validated chart-v8 response."""

    schema_version: str
    symbol: str
    currency: str
    instrument_type: str
    exchange_timezone: str
    interval: str
    session_dates: tuple[date, ...]
    first_timestamp: int
    last_timestamp: int
    record_count: int
    dividend_event_count: int
    split_event_count: int
    capital_gain_event_count: int
    content_sha256: str
    byte_count: int


@dataclass(frozen=True, slots=True)
class _PriceRow:
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    adjusted_close: Decimal
    volume: int


@dataclass(frozen=True, slots=True)
class _ChartActions:
    dividends: dict[date, Decimal]
    splits: dict[date, Decimal]
    capital_gains: dict[date, Decimal]
    dividend_event_count: int
    split_event_count: int
    capital_gain_event_count: int


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateJsonKeyError
        result[key] = value
    return result


def _reject_nonfinite_constant(_value: str) -> object:
    raise ValueError


def _bounded_numeric_text(value: str, *, pattern: re.Pattern[str]) -> str:
    """Reject hostile precision/exponents before constructing an exact numeric value."""
    matched = pattern.fullmatch(value)
    if matched is None:
        raise _NumericBoundsError
    integer_digits = matched.group("integer")
    fraction_digits = matched.group("fraction") or ""
    if len(integer_digits) + len(fraction_digits) > _MAX_NUMERIC_DIGITS:
        raise _NumericBoundsError
    exponent_text = matched.group("exponent")
    if exponent_text is not None:
        unsigned_exponent = exponent_text.lstrip("+-")
        # Bound the token length before int conversion so a syntactically valid
        # exponent containing millions of leading zeroes is also cheap to reject.
        if len(unsigned_exponent) > 3:
            raise _NumericBoundsError
        if abs(int(exponent_text)) > _MAX_ABS_EXPLICIT_EXPONENT:
            raise _NumericBoundsError
    return value


def _parse_bounded_json_decimal(value: str) -> Decimal:
    return Decimal(_bounded_numeric_text(value, pattern=_JSON_NUMBER))


def _parse_bounded_json_integer(value: str) -> int:
    return int(_bounded_numeric_text(value, pattern=_JSON_NUMBER))


def _decode_payload(payload: object) -> dict[str, object]:
    if type(payload) is not bytes:
        raise YahooChartValidationError("Yahoo chart payload must be exact bytes.")
    if not payload or len(payload) > _MAX_PAYLOAD_BYTES:
        raise YahooChartValidationError("Yahoo chart payload has an invalid byte size.")
    try:
        decoded = json.loads(
            payload.decode("utf-8", errors="strict"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_float=_parse_bounded_json_decimal,
            parse_int=_parse_bounded_json_integer,
            parse_constant=_reject_nonfinite_constant,
        )
    except _NumericBoundsError:
        raise YahooChartValidationError(
            "Yahoo chart numeric token exceeded bounded precision or exponent."
        ) from None
    except (json.JSONDecodeError, _DuplicateJsonKeyError, UnicodeError, ValueError):
        raise YahooChartValidationError("Yahoo chart payload is not strict JSON.") from None
    except (MemoryError, RecursionError):
        raise YahooChartValidationError("Yahoo chart payload exceeded structural limits.") from None
    if type(decoded) is not dict:
        raise YahooChartValidationError("Yahoo chart root must be an object.")
    return decoded


def _object(value: object, *, field: str) -> dict[str, object]:
    if type(value) is not dict:
        raise YahooChartValidationError(f"Yahoo chart {field} must be an object.")
    return value


def _array(value: object, *, field: str) -> list[object]:
    if type(value) is not list:
        raise YahooChartValidationError(f"Yahoo chart {field} must be an array.")
    return value


def _decimal_number(value: object, *, field: str, positive: bool) -> Decimal:
    if type(value) is int:
        if value.bit_length() > _MAX_FRACTION_COMPONENT_BITS:
            raise YahooChartValidationError(f"Yahoo chart {field} is outside numeric bounds.")
        converted = Decimal(value)
    elif type(value) is Decimal:
        converted = value
    else:
        raise YahooChartValidationError(f"Yahoo chart {field} must be numeric.")
    if not converted.is_finite():
        raise YahooChartValidationError(f"Yahoo chart {field} must be finite.")
    decimal_tuple = converted.as_tuple()
    exponent = decimal_tuple.exponent
    first_significant = 0
    last_significant = len(decimal_tuple.digits)
    while first_significant < last_significant - 1 and decimal_tuple.digits[first_significant] == 0:
        first_significant += 1
    while (
        last_significant > first_significant + 1 and decimal_tuple.digits[last_significant - 1] == 0
    ):
        last_significant -= 1
    significant_digits = last_significant - first_significant
    if (
        type(exponent) is not int
        or significant_digits > _MAX_NUMERIC_DIGITS
        or exponent < _MIN_DECIMAL_TUPLE_EXPONENT
        or exponent > _MAX_DECIMAL_TUPLE_EXPONENT
        or (
            converted != 0
            and not (_MIN_ADJUSTED_EXPONENT <= converted.adjusted() <= _MAX_ADJUSTED_EXPONENT)
        )
    ):
        raise YahooChartValidationError(f"Yahoo chart {field} is outside numeric bounds.")
    try:
        as_float = float(converted)
    except (OverflowError, ValueError):
        raise YahooChartValidationError(f"Yahoo chart {field} is outside numeric bounds.") from None
    if not math.isfinite(as_float):
        raise YahooChartValidationError(f"Yahoo chart {field} must be finite.")
    if (positive and converted <= 0) or (not positive and converted < 0):
        qualifier = "positive" if positive else "nonnegative"
        raise YahooChartValidationError(f"Yahoo chart {field} must be {qualifier}.")
    return converted


def _timestamp(value: object, *, field: str) -> int:
    if type(value) is not int or value <= 0:
        raise YahooChartValidationError(
            f"Yahoo chart {field} must be a positive integer timestamp."
        )
    try:
        datetime.fromtimestamp(value, tz=UTC)
    except (OverflowError, OSError, ValueError):
        raise YahooChartValidationError(
            f"Yahoo chart {field} is outside timestamp bounds."
        ) from None
    return value


def _session_date(timestamp: int) -> date:
    try:
        return datetime.fromtimestamp(timestamp, tz=UTC).astimezone(_EASTERN).date()
    except (OverflowError, OSError, ValueError):
        raise YahooChartValidationError(
            "Yahoo chart timestamp is outside calendar bounds."
        ) from None


def _validated_request(request: object) -> HistoryRequest:
    if type(request) is not HistoryRequest:
        raise YahooChartValidationError("Yahoo chart comparison models have invalid types.")
    try:
        return HistoryRequest.model_validate(
            request.model_dump(mode="python", warnings=False), strict=True
        )
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ):
        raise YahooChartValidationError("Yahoo chart comparison models are invalid.") from None


def _validated_models(
    request: object,
    parsed: object,
) -> tuple[HistoryRequest, ParsedHistory]:
    if type(request) is not HistoryRequest or type(parsed) is not ParsedHistory:
        raise YahooChartValidationError("Yahoo chart comparison models have invalid types.")
    validated_request = _validated_request(request)
    try:
        validated_parsed = ParsedHistory.model_validate(
            parsed.model_dump(mode="python", warnings=False), strict=True
        )
    except (
        AttributeError,
        PydanticSerializationError,
        TypeError,
        ValidationError,
        ValueError,
    ):
        raise YahooChartValidationError("Yahoo chart comparison models are invalid.") from None
    if validated_parsed.symbol != validated_request.symbol:
        raise YahooChartValidationError("Yahoo chart comparison symbols disagree.")
    return validated_request, validated_parsed


def _validate_meta(result: dict[str, object], symbol: str) -> dict[str, object]:
    meta = _object(result.get("meta"), field="metadata")
    expected = {
        "symbol": symbol,
        "currency": _EXPECTED_CURRENCY,
        "instrumentType": _EXPECTED_INSTRUMENT_TYPE,
        "exchangeTimezoneName": _EXPECTED_TIMEZONE,
        "dataGranularity": _EXPECTED_INTERVAL,
    }
    for field, expected_value in expected.items():
        value = meta.get(field)
        if type(value) is not str or value != expected_value:
            raise YahooChartValidationError("Yahoo chart metadata identity is invalid.")
    return meta


def _parse_timestamps(
    result: dict[str, object],
    request: HistoryRequest,
) -> tuple[tuple[int, ...], tuple[date, ...]]:
    raw_timestamps = _array(result.get("timestamp"), field="timestamps")
    if not raw_timestamps:
        raise YahooChartValidationError("Yahoo chart timestamps are empty.")
    timestamps = tuple(_timestamp(value, field="timestamp") for value in raw_timestamps)
    if timestamps != tuple(sorted(timestamps)) or len(timestamps) != len(set(timestamps)):
        raise YahooChartValidationError("Yahoo chart timestamps must be sorted and unique.")
    dates = tuple(_session_date(timestamp) for timestamp in timestamps)
    if len(dates) != len(set(dates)):
        raise YahooChartValidationError("Yahoo chart timestamps contain duplicate session dates.")
    if any(session_date < request.start or session_date >= request.end for session_date in dates):
        raise YahooChartValidationError("Yahoo chart timestamp exceeded the requested window.")
    return timestamps, dates


def _validate_timestamps(
    result: dict[str, object],
    request: HistoryRequest,
    records: tuple[SourceRecord, ...],
) -> tuple[tuple[int, ...], tuple[date, ...]]:
    timestamps, dates = _parse_timestamps(result, request)
    if dates != tuple(record.session_date for record in records):
        raise YahooChartValidationError("Yahoo chart session dates disagree with parsed history.")
    return timestamps, dates


def _extract_price_rows(result: dict[str, object], count: int) -> tuple[_PriceRow, ...]:
    indicators = _object(result.get("indicators"), field="indicators")
    if set(indicators) != {"quote", "adjclose"}:
        raise YahooChartValidationError("Yahoo chart indicator schema is invalid.")
    quotes = _array(indicators.get("quote"), field="quote indicators")
    adjusted = _array(indicators.get("adjclose"), field="adjusted indicators")
    if len(quotes) != 1 or len(adjusted) != 1:
        raise YahooChartValidationError("Yahoo chart requires one quote and adjusted indicator.")
    quote = _object(quotes[0], field="quote indicator")
    adjclose = _object(adjusted[0], field="adjusted indicator")
    if set(quote) != set(_QUOTE_FIELDS) or set(adjclose) != {"adjclose"}:
        raise YahooChartValidationError("Yahoo chart price-field schema is invalid.")

    arrays = {field: _array(quote.get(field), field=f"{field} values") for field in _QUOTE_FIELDS}
    arrays["adjclose"] = _array(adjclose.get("adjclose"), field="adjusted-close values")
    if any(len(values) != count for values in arrays.values()):
        raise YahooChartValidationError("Yahoo chart price arrays are not timestamp-aligned.")

    rows: list[_PriceRow] = []
    for index in range(count):
        open_value = _decimal_number(arrays["open"][index], field="open", positive=True)
        high_value = _decimal_number(arrays["high"][index], field="high", positive=True)
        low_value = _decimal_number(arrays["low"][index], field="low", positive=True)
        close_value = _decimal_number(arrays["close"][index], field="close", positive=True)
        adjusted_value = _decimal_number(
            arrays["adjclose"][index], field="adjusted close", positive=True
        )
        volume_value = arrays["volume"][index]
        if type(volume_value) is not int or not 0 <= volume_value <= _MAX_VOLUME:
            raise YahooChartValidationError(
                "Yahoo chart volume must be an integral nonnegative value within bounds."
            )
        if high_value < max(open_value, low_value, close_value):
            raise YahooChartValidationError("Yahoo chart high is below an OHLC component.")
        if low_value > min(open_value, high_value, close_value):
            raise YahooChartValidationError("Yahoo chart low is above an OHLC component.")
        rows.append(
            _PriceRow(open_value, high_value, low_value, close_value, adjusted_value, volume_value)
        )
    return tuple(rows)


def _validate_price_arrays(
    result: dict[str, object],
    records: tuple[SourceRecord, ...],
    count: int,
) -> None:
    rows = _extract_price_rows(result, count)
    for row, record in zip(rows, records, strict=True):
        if (
            row.open != record.open
            or row.high != record.high
            or row.low != record.low
            or row.close != record.close
            or row.adjusted_close != record.adjusted_close
            or row.volume != record.volume
        ):
            raise YahooChartValidationError(
                "Yahoo chart numeric values disagree with parsed history."
            )


def _event_timestamp(key: object, event: dict[str, object]) -> tuple[int, date]:
    if type(key) is not str or _EPOCH_KEY.fullmatch(key) is None:
        raise YahooChartValidationError("Yahoo chart action identity is invalid.")
    key_timestamp = _timestamp(int(key), field="action key")
    event_timestamp = _timestamp(event.get("date"), field="action date")
    if event_timestamp != key_timestamp:
        raise YahooChartValidationError("Yahoo chart action timestamps disagree.")
    return event_timestamp, _session_date(event_timestamp)


def _action_map(events: dict[str, object], name: str) -> dict[str, object]:
    value = events.get(name, {})
    if type(value) is not dict:
        raise YahooChartValidationError("Yahoo chart action collection must be an object.")
    return value


def _parse_split_ratio(value: object) -> tuple[Decimal, Decimal]:
    if type(value) is not str or value.count(":") != 1:
        raise YahooChartValidationError("Yahoo chart split ratio is invalid.")
    numerator_text, denominator_text = value.split(":", 1)
    try:
        numerator = Decimal(_bounded_numeric_text(numerator_text, pattern=_SPLIT_COMPONENT))
        denominator = Decimal(_bounded_numeric_text(denominator_text, pattern=_SPLIT_COMPONENT))
        numerator = _decimal_number(numerator, field="split numerator", positive=True)
        denominator = _decimal_number(denominator, field="split denominator", positive=True)
    except (InvalidOperation, _NumericBoundsError, YahooChartValidationError):
        raise YahooChartValidationError("Yahoo chart split ratio is invalid.") from None
    return numerator, denominator


def _finite_fraction_decimal(
    value: Fraction,
    *,
    field: str,
    positive: bool = True,
) -> Decimal:
    """Convert an exact rational without consulting the ambient Decimal context."""
    numerator = value.numerator
    denominator = value.denominator
    if (
        numerator.bit_length() > _MAX_FRACTION_COMPONENT_BITS
        or denominator.bit_length() > _MAX_FRACTION_COMPONENT_BITS
    ):
        raise YahooChartValidationError(f"Yahoo chart {field} is outside numeric bounds.")
    power_of_two = 0
    power_of_five = 0
    while denominator % 2 == 0:
        denominator //= 2
        power_of_two += 1
    while denominator % 5 == 0:
        denominator //= 5
        power_of_five += 1
    if denominator != 1:
        raise YahooChartValidationError(
            f"Yahoo chart {field} has no finite decimal representation."
        )
    decimal_places = max(power_of_two, power_of_five)
    scaled = abs(numerator)
    scaled *= 2 ** (decimal_places - power_of_two)
    scaled *= 5 ** (decimal_places - power_of_five)
    digits = str(scaled)
    if decimal_places:
        digits = digits.zfill(decimal_places + 1)
        rendered = f"{digits[:-decimal_places]}.{digits[-decimal_places:]}"
    else:
        rendered = digits
    if numerator < 0:
        rendered = f"-{rendered}"
    converted = Decimal(rendered)
    return _decimal_number(converted, field=field, positive=positive)


def _extract_actions(result: dict[str, object], dates: tuple[date, ...]) -> _ChartActions:
    raw_events = result.get("events", {})
    events = _object(raw_events, field="events")
    if not set(events) <= _ACTION_FIELDS:
        raise YahooChartValidationError("Yahoo chart action schema is invalid.")
    eligible_dates = set(dates)
    exact_dividends: dict[date, Fraction] = {}
    exact_splits: dict[date, Fraction] = {}
    exact_capital_gains: dict[date, Fraction] = {}

    dividend_events = _action_map(events, "dividends")
    for key, raw_event in dividend_events.items():
        event = _object(raw_event, field="dividend event")
        _, session_date = _event_timestamp(key, event)
        if session_date not in eligible_dates:
            raise YahooChartValidationError("Yahoo chart action is outside returned sessions.")
        amount = _decimal_number(
            event.get("amount"),
            field="dividend amount",
            positive=False,
        )
        exact_dividends[session_date] = exact_dividends.get(
            session_date,
            Fraction(),
        ) + Fraction(amount)

    split_events = _action_map(events, "splits")
    for key, raw_event in split_events.items():
        event = _object(raw_event, field="split event")
        _, session_date = _event_timestamp(key, event)
        if session_date not in eligible_dates:
            raise YahooChartValidationError("Yahoo chart action is outside returned sessions.")
        numerator = _decimal_number(event.get("numerator"), field="split numerator", positive=True)
        denominator = _decimal_number(
            event.get("denominator"), field="split denominator", positive=True
        )
        ratio_numerator, ratio_denominator = _parse_split_ratio(event.get("splitRatio"))
        if numerator != ratio_numerator or denominator != ratio_denominator:
            raise YahooChartValidationError("Yahoo chart split representations disagree.")
        factor = Fraction(numerator) / Fraction(denominator)
        _finite_fraction_decimal(factor, field="split factor")
        exact_splits[session_date] = exact_splits.get(session_date, Fraction(1)) * factor

    capital_events = _action_map(events, "capitalGains")
    for key, raw_event in capital_events.items():
        event = _object(raw_event, field="capital-gains event")
        _, session_date = _event_timestamp(key, event)
        if session_date not in eligible_dates:
            raise YahooChartValidationError("Yahoo chart action is outside returned sessions.")
        amount = _decimal_number(event.get("amount"), field="capital-gains amount", positive=True)
        exact_capital_gains[session_date] = exact_capital_gains.get(
            session_date,
            Fraction(),
        ) + Fraction(amount)

    dividends = {
        session_date: _finite_fraction_decimal(
            value,
            field="dividend aggregate",
            positive=False,
        )
        for session_date, value in exact_dividends.items()
    }
    splits = {
        session_date: _finite_fraction_decimal(value, field="split aggregate")
        for session_date, value in exact_splits.items()
    }
    capital_gains = {
        session_date: _finite_fraction_decimal(value, field="capital-gains aggregate")
        for session_date, value in exact_capital_gains.items()
    }

    return _ChartActions(
        dividends,
        splits,
        capital_gains,
        len(dividend_events),
        len(split_events),
        len(capital_events),
    )


def _validate_actions(
    result: dict[str, object],
    records: tuple[SourceRecord, ...],
    dates: tuple[date, ...],
) -> tuple[int, int, int]:
    actions = _extract_actions(result, dates)
    for record in records:
        if record.cash_distribution != actions.dividends.get(record.session_date, Decimal(0)):
            raise YahooChartValidationError("Yahoo chart dividends disagree with parsed history.")
        if record.split_factor != actions.splits.get(record.session_date, Decimal(0)):
            raise YahooChartValidationError("Yahoo chart splits disagree with parsed history.")
        raw_capital_gain = actions.capital_gains.get(record.session_date)
        if raw_capital_gain is None:
            if record.capital_gains not in (None, Decimal(0)):
                raise YahooChartValidationError(
                    "Yahoo chart capital gains disagree with parsed history."
                )
        elif record.capital_gains is None or record.capital_gains != raw_capital_gain:
            raise YahooChartValidationError(
                "Yahoo chart capital gains disagree with parsed history."
            )
    return (
        actions.dividend_event_count,
        actions.split_event_count,
        actions.capital_gain_event_count,
    )


def _chart_result(payload: bytes) -> dict[str, object]:
    document = _decode_payload(payload)
    if set(document) != {"chart"}:
        raise YahooChartValidationError("Yahoo chart top-level schema is invalid.")
    chart = _object(document.get("chart"), field="envelope")
    if set(chart) != {"result", "error"} or chart.get("error") is not None:
        raise YahooChartValidationError(
            "Yahoo chart provider error or envelope drift was detected."
        )
    results = _array(chart.get("result"), field="results")
    if len(results) != 1:
        raise YahooChartValidationError("Yahoo chart requires exactly one result.")
    return _object(results[0], field="result")


def _validate_chart(
    payload: bytes,
    request: HistoryRequest,
    parsed: ParsedHistory,
) -> YahooChartV8Metadata:
    result = _chart_result(payload)
    _validate_meta(result, request.symbol)
    timestamps, dates = _validate_timestamps(result, request, parsed.records)
    _validate_price_arrays(result, parsed.records, len(timestamps))
    dividend_count, split_count, capital_count = _validate_actions(result, parsed.records, dates)
    return YahooChartV8Metadata(
        schema_version="mrie.yahoo_chart_v8_metadata.v1",
        symbol=request.symbol,
        currency=_EXPECTED_CURRENCY,
        instrument_type=_EXPECTED_INSTRUMENT_TYPE,
        exchange_timezone=_EXPECTED_TIMEZONE,
        interval=_EXPECTED_INTERVAL,
        session_dates=dates,
        first_timestamp=timestamps[0],
        last_timestamp=timestamps[-1],
        record_count=len(timestamps),
        dividend_event_count=dividend_count,
        split_event_count=split_count,
        capital_gain_event_count=capital_count,
        content_sha256=hashlib.sha256(payload).hexdigest().upper(),
        byte_count=len(payload),
    )


def _parse_chart(payload: bytes, request: HistoryRequest) -> ParsedHistory:
    result = _chart_result(payload)
    _validate_meta(result, request.symbol)
    timestamps, dates = _parse_timestamps(result, request)
    rows = _extract_price_rows(result, len(timestamps))
    actions = _extract_actions(result, dates)
    try:
        records = tuple(
            SourceRecord(
                session_date=session_date,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                adjusted_close=row.adjusted_close,
                volume=row.volume,
                cash_distribution=actions.dividends.get(session_date, Decimal(0)),
                split_factor=actions.splits.get(session_date, Decimal(0)),
                capital_gains=actions.capital_gains.get(session_date),
            )
            for session_date, row in zip(dates, rows, strict=True)
        )
        parsed = ParsedHistory(
            symbol=request.symbol,
            history_basis="LATEST_REVISED_HISTORY",
            records=records,
        )
    except (ValidationError, ValueError):
        raise YahooChartValidationError("Yahoo chart rows cannot form source records.") from None
    # The validator re-checks the freshly parsed history against the same bytes so the
    # parser can never accept a payload the validator would reject.
    _validate_chart(payload, request, parsed)
    return parsed


def parse_yahoo_chart_v8(payload: object, request: object) -> ParsedHistory:
    """Parse exact chart-v8 bytes into validated source-aligned history for one request."""
    if type(payload) is not bytes:
        raise YahooChartValidationError("Yahoo chart payload must be exact bytes.")
    validated_request = _validated_request(request)
    try:
        return _parse_chart(payload, validated_request)
    except YahooChartValidationError:
        raise
    except Exception:
        raise YahooChartValidationError("Yahoo chart payload failed parsing.") from None


def validate_yahoo_chart_v8(
    payload: object,
    request: object,
    parsed: object,
) -> YahooChartV8Metadata:
    """Validate raw chart-v8 bytes against one request and parsed source-aligned history."""
    if type(payload) is not bytes:
        raise YahooChartValidationError("Yahoo chart payload must be exact bytes.")
    validated_request, validated_parsed = _validated_models(request, parsed)
    try:
        return _validate_chart(payload, validated_request, validated_parsed)
    except YahooChartValidationError:
        raise
    except Exception:
        raise YahooChartValidationError("Yahoo chart payload failed validation.") from None
