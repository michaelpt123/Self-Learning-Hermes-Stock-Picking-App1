"""Typed source requests, payload rows, results, and manifests."""

from __future__ import annotations

import hashlib
import re
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from mrie.sources.universe import CORE_UNIVERSE

IDENTIFIER_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")


class SourceClientMode(StrEnum):
    """Whether a typed client is synthetic or would perform live access."""

    SYNTHETIC_TEST = "SYNTHETIC_TEST"
    LIVE = "LIVE"


class SourceManifestStatus(StrEnum):
    """Accepted source-manifest publication states."""

    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    INVALID = "INVALID"


class HistoryRequest(BaseModel):
    """One deterministic daily-history request for a frozen-universe symbol."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    symbol: str
    start: date
    end: date
    interval: Literal["1d"] = "1d"
    auto_adjust: Literal[False] = False
    actions: Literal[True] = True
    prepost: Literal[False] = False
    repair: Literal[False] = False
    keepna: Literal[True] = True

    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, value: str) -> str:
        normalized = value.strip().upper()
        if normalized not in CORE_UNIVERSE:
            raise ValueError("symbol is outside the frozen MRIE universe")
        return normalized

    @model_validator(mode="after")
    def validate_date_order(self) -> HistoryRequest:
        if self.start >= self.end:
            raise ValueError("history request end must be after start")
        return self


class SourceRecord(BaseModel):
    """One lossless, source-aligned yfinance daily row before normalization."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    session_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    adjusted_close: Decimal
    volume: int = Field(ge=0)
    cash_distribution: Decimal = Decimal(0)
    split_factor: Decimal = Decimal(0)
    capital_gains: Decimal | None = None

    @model_validator(mode="after")
    def validate_market_values(self) -> SourceRecord:
        prices = (self.open, self.high, self.low, self.close, self.adjusted_close)
        if any(not value.is_finite() or value <= 0 for value in prices):
            raise ValueError("price values must be finite and positive")
        if self.high < max(self.open, self.low, self.close):
            raise ValueError("high is below an OHLC component")
        if self.low > min(self.open, self.high, self.close):
            raise ValueError("low is above an OHLC component")
        actions = (self.cash_distribution, self.split_factor)
        if any(not value.is_finite() or value < 0 for value in actions):
            raise ValueError("distribution and split values must be finite and nonnegative")
        if self.capital_gains is not None and (
            not self.capital_gains.is_finite() or self.capital_gains < 0
        ):
            raise ValueError("capital gains must be finite and nonnegative")
        return self


class ParsedHistory(BaseModel):
    """Validated source-aligned records from one complete payload."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    symbol: str
    history_basis: Literal["LATEST_REVISED_HISTORY"]
    records: tuple[SourceRecord, ...]

    @model_validator(mode="after")
    def validate_record_order(self) -> ParsedHistory:
        dates = [record.session_date for record in self.records]
        if not dates:
            raise ValueError("source history must contain at least one row")
        if dates != sorted(dates) or len(dates) != len(set(dates)):
            raise ValueError("source history dates must be sorted and unique")
        return self


class ProviderPage(BaseModel):
    """One typed page returned by a source client boundary."""

    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", frozen=True)
    cursor: str | None
    next_cursor: str | None
    payload: bytes
    content_type: str
    request_identity: str
    final_url: str
    retrieval_started_at: datetime
    retrieval_time: datetime
    complete: bool

    @field_validator("retrieval_started_at", "retrieval_time")
    @classmethod
    def require_aware_datetime(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("retrieval timestamps must be timezone-aware")
        return value

    @model_validator(mode="after")
    def validate_time_order(self) -> ProviderPage:
        if self.retrieval_time < self.retrieval_started_at:
            raise ValueError("retrieval time precedes retrieval start")
        return self


class AdapterResult(BaseModel):
    """Complete validated adapter result before immutable publication."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    request: HistoryRequest
    page: ProviderPage
    parsed: ParsedHistory
    safe_request_identity: str
    content_sha256: str = Field(pattern=r"^[A-F0-9]{64}$")

    @model_validator(mode="after")
    def validate_complete_result(self) -> AdapterResult:
        if (
            not self.page.complete
            or self.page.cursor is not None
            or self.page.next_cursor is not None
        ):
            raise ValueError("adapter result requires one complete unpaginated provider page")
        digest = hashlib.sha256(self.page.payload).hexdigest().upper()
        if digest != self.content_sha256:
            raise ValueError("adapter result content hash does not match its provider payload")
        if self.parsed.symbol != self.request.symbol:
            raise ValueError("adapter result symbol does not match its request")
        if any(
            record.session_date < self.request.start or record.session_date >= self.request.end
            for record in self.parsed.records
        ):
            raise ValueError("adapter result contains a record outside its request range")
        if not self.safe_request_identity or len(self.safe_request_identity) > 2_048:
            raise ValueError("adapter result request identity is invalid")
        return self


class SourceManifest(BaseModel):
    """Typed implementation of the accepted mrie.source_manifest.v1 schema."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal["mrie.source_manifest.v1"] = "mrie.source_manifest.v1"
    contract_version: Literal["mrie.contracts.v1"] = "mrie.contracts.v1"
    source_manifest_id: str
    source_name: str = Field(min_length=1, max_length=255)
    source_version: str | None = Field(default=None, min_length=1, max_length=128)
    source_type: Literal["OFFICIAL", "VENDOR", "PUBLICATION", "USER_SUPPLIED", "SYNTHETIC_TEST"]
    request_or_document_identity: str | None = Field(default=None, min_length=1, max_length=2_048)
    retrieval_started_at: datetime
    retrieval_time: datetime
    coverage_start: datetime | None
    coverage_end: datetime | None
    publication_time: datetime | None
    content_sha256: str = Field(pattern=r"^[A-Fa-f0-9]{64}$")
    byte_count: int = Field(ge=0)
    record_count: int | None = Field(default=None, ge=0)
    source_schema_version: str | None = Field(default=None, min_length=1, max_length=128)
    schema_mapping_version: str
    licensing_status: Literal["APPROVED", "RESTRICTED", "DISPLAY_ONLY", "UNKNOWN", "SYNTHETIC_ONLY"]
    licensing_notes: str | None = Field(default=None, max_length=4_096)
    retention_constraints: tuple[str, ...] = ()
    run_id: str
    status: SourceManifestStatus
    created_at: datetime

    @field_validator("source_manifest_id", "schema_mapping_version", "run_id")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        if len(value) > 255 or IDENTIFIER_PATTERN.fullmatch(value) is None:
            raise ValueError("manifest identifier is invalid")
        return value

    @field_validator("retention_constraints")
    @classmethod
    def validate_retention_constraints(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(value)) != len(value):
            raise ValueError("retention constraints must be unique")
        if any(not item or len(item) > 255 for item in value):
            raise ValueError("retention constraints must contain bounded nonempty strings")
        return value

    @field_validator(
        "retrieval_started_at",
        "retrieval_time",
        "coverage_start",
        "coverage_end",
        "publication_time",
        "created_at",
    )
    @classmethod
    def validate_manifest_datetime(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("manifest timestamps must be timezone-aware")
        return value

    @model_validator(mode="after")
    def validate_manifest_state(self) -> SourceManifest:
        if self.status is SourceManifestStatus.COMPLETE and self.record_count is None:
            raise ValueError("complete source manifest requires record count")
        if self.retrieval_time < self.retrieval_started_at:
            raise ValueError("manifest retrieval time precedes retrieval start")
        if self.coverage_start and self.coverage_end and self.coverage_end < self.coverage_start:
            raise ValueError("manifest coverage end precedes start")
        if self.created_at < self.retrieval_time:
            raise ValueError("manifest creation time precedes retrieval time")
        if self.source_type == "SYNTHETIC_TEST" and self.licensing_status != "SYNTHETIC_ONLY":
            raise ValueError("synthetic source manifest requires synthetic-only licensing status")
        if self.licensing_status == "SYNTHETIC_ONLY" and self.source_type != "SYNTHETIC_TEST":
            raise ValueError("synthetic-only licensing status requires a synthetic source manifest")
        if self.status is SourceManifestStatus.COMPLETE:
            if self.record_count is None or self.record_count < 1:
                raise ValueError("complete source manifest requires records")
            if self.byte_count < 1:
                raise ValueError("complete source manifest requires content bytes")
            if self.request_or_document_identity is None:
                raise ValueError("complete source manifest requires request identity")
            if self.coverage_start is None or self.coverage_end is None:
                raise ValueError("complete source manifest requires coverage")
            if self.source_version is None or self.source_schema_version is None:
                raise ValueError("complete source manifest requires source versions")
        if (
            self.source_name == "Yahoo Finance via yfinance"
            and self.source_type != "SYNTHETIC_TEST"
        ):
            if self.source_type != "VENDOR" or self.licensing_status != "UNKNOWN":
                raise ValueError("live Yahoo source manifests require vendor/unknown licensing")
            if self.licensing_notes is None or "ADR 0008" not in self.licensing_notes:
                raise ValueError("live Yahoo source manifests require the ADR 0008 risk note")
        return self
