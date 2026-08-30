"""Versioned yfinance-to-MRIE field mapping."""

from __future__ import annotations

from pathlib import Path
from typing import Literal, cast

import yaml  # type: ignore[import-untyped]
from pydantic import BaseModel, ConfigDict, field_validator, model_validator
from yaml.constructor import ConstructorError  # type: ignore[import-untyped]
from yaml.nodes import MappingNode, ScalarNode  # type: ignore[import-untyped]
from yaml.resolver import BaseResolver  # type: ignore[import-untyped]

from mrie.errors import SourceConfigurationError
from mrie.paths import safe_read_text

EXPECTED_FIELDS = {
    "Date": None,
    "Open": "price.open",
    "High": "price.high",
    "Low": "price.low",
    "Close": "price.close",
    "Adj Close": "price.adjusted_close",
    "Volume": "volume.shares",
    "Dividends": "distribution.cash_per_share",
    "Stock Splits": "corporate_action.split_factor",
    "Capital Gains": None,
}

EXPECTED_FIELD_MAPPINGS = {
    "Date": (None, "SESSION_DATE"),
    "Open": ("price.open", "MAP"),
    "High": ("price.high", "MAP"),
    "Low": ("price.low", "MAP"),
    "Close": ("price.close", "MAP"),
    "Adj Close": ("price.adjusted_close", "MAP"),
    "Volume": ("volume.shares", "MAP"),
    "Dividends": ("distribution.cash_per_share", "MAP_WHEN_NONZERO"),
    "Stock Splits": ("corporate_action.split_factor", "MAP_WHEN_NONZERO"),
    "Capital Gains": (None, "PRESERVE_RAW_DATA_INSUFFICIENT"),
}

_INVALID_MAPPING = object()


class _UniqueKeySafeLoader(yaml.SafeLoader):  # type: ignore[misc]
    """Safe YAML loader that rejects ambiguous keys and boolean aliases."""


def _construct_unique_mapping(
    loader: _UniqueKeySafeLoader,
    node: MappingNode,
    deep: bool = False,
) -> dict[object, object]:
    """Construct one YAML mapping only when every key is unique and hashable."""
    loader.flatten_mapping(node)
    parsed: dict[object, object] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in parsed
        except TypeError as exc:
            raise ConstructorError(
                None, None, "mapping key is not hashable", key_node.start_mark
            ) from exc
        if duplicate:
            raise ConstructorError(None, None, "duplicate mapping key", key_node.start_mark)
        parsed[key] = loader.construct_object(value_node, deep=deep)
    return parsed


def _construct_exact_boolean(
    _loader: _UniqueKeySafeLoader,
    node: ScalarNode,
) -> bool:
    """Accept only lowercase YAML true/false tokens for governed flags."""
    if node.value not in {"true", "false"}:
        raise ConstructorError(None, None, "boolean token is not exact", node.start_mark)
    return cast(bool, node.value == "true")


_UniqueKeySafeLoader.add_constructor(
    BaseResolver.DEFAULT_MAPPING_TAG,
    _construct_unique_mapping,
)
_UniqueKeySafeLoader.add_constructor("tag:yaml.org,2002:bool", _construct_exact_boolean)


class RequestParameters(BaseModel):
    """Frozen yfinance daily-history semantics."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    interval: Literal["1d"]
    auto_adjust: Literal[False]
    actions: Literal[True]
    prepost: Literal[False]
    repair: Literal[False]
    keepna: Literal[True]

    @field_validator("auto_adjust", "actions", "prepost", "repair", "keepna", mode="before")
    @classmethod
    def require_exact_boolean(cls, value: object) -> object:
        """Reject numeric or string laundering into governed boolean settings."""
        if type(value) is not bool:
            raise ValueError("source request flags must use exact boolean tokens")
        return value


class FieldMapping(BaseModel):
    """One provider field and its canonical disposition."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    provider_field: str
    canonical_field: str | None
    disposition: Literal[
        "SESSION_DATE",
        "MAP",
        "MAP_WHEN_NONZERO",
        "PRESERVE_RAW_DATA_INSUFFICIENT",
    ]


class YFinanceMapping(BaseModel):
    """The only mapping version authorized for Checkpoint 3A."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal["mrie.source_mapping.v1"]
    contract_version: Literal["mrie.contracts.v1"]
    mapping_version: Literal["mrie.yfinance.v1"]
    provider_id: Literal["yahoo_finance"]
    client_library: Literal["yfinance"]
    compatible_client_versions: Literal["==1.7.0"]
    provider_endpoint: Literal["yfinance.Ticker.history"]
    history_basis: Literal["LATEST_REVISED_HISTORY"]
    request_parameters: RequestParameters
    fields: tuple[FieldMapping, ...]

    @model_validator(mode="after")
    def validate_complete_mapping(self) -> YFinanceMapping:
        actual = {
            field.provider_field: (field.canonical_field, field.disposition)
            for field in self.fields
        }
        if actual != EXPECTED_FIELD_MAPPINGS or len(actual) != len(self.fields):
            raise ValueError("source mapping fields do not match mrie.yfinance.v1")
        return self


def load_yfinance_mapping(root: Path) -> YFinanceMapping:
    """Load the fixed project-local mapping without exposing invalid values."""
    path = root / "config/sources/yfinance.v1.yaml"
    parsed: object = _INVALID_MAPPING
    try:
        parsed = yaml.load(safe_read_text(path, root), Loader=_UniqueKeySafeLoader)
        parsed = YFinanceMapping.model_validate(parsed)
    except Exception:
        parsed = _INVALID_MAPPING
    if not isinstance(parsed, YFinanceMapping):
        raise SourceConfigurationError("The governed yfinance mapping is invalid.") from None
    return parsed
