"""Synthetic validation adapter retained beside the separate live 3B boundary."""

from __future__ import annotations

import hashlib
import json
import stat
from collections.abc import Callable
from datetime import UTC, date, datetime, time
from decimal import Decimal, InvalidOperation
from email.parser import Parser
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from pydantic_core import PydanticSerializationError

from mrie.errors import (
    GovernedFileError,
    SourceAccessNotAuthorizedError,
    SourceConfigurationError,
    SourceRequestError,
    SourceResponseError,
    SourceSchemaError,
)
from mrie.paths import (
    AUTHORIZED_ROOT,
    governed_lexical_path,
    hold_governed_directory_inventory,
    is_reparse_stat,
    safe_read_text,
    validate_project_root,
)
from mrie.settings import SourceSettings
from mrie.sources.mapping import YFinanceMapping
from mrie.sources.models import (
    AdapterResult,
    HistoryRequest,
    ParsedHistory,
    ProviderPage,
    SourceClientMode,
    SourceManifest,
    SourceManifestStatus,
    SourceRecord,
)
from mrie.sources.retry import RetryPolicy, collect_pages
from mrie.sources.security import safe_request_identity
from mrie.sources.storage import ImmutablePayloadStore, StoredPayload


class HistoryPageClient(Protocol):
    """Typed page client used by the synthetic validation path."""

    mode: SourceClientMode

    def fetch_page(self, request: HistoryRequest, cursor: str | None) -> ProviderPage:
        """Return one page or raise a secret-free typed source error."""


def _require_synthetic_client(client: object) -> None:
    """Fail closed on missing, hostile, or non-synthetic client mode state."""
    try:
        mode = object.__getattribute__(client, "mode")
    except Exception:
        mode = None
    if mode is not SourceClientMode.SYNTHETIC_TEST:
        raise SourceAccessNotAuthorizedError(
            "The synthetic adapter path prohibits live Yahoo/yfinance access."
        ) from None


class _YFinanceRow(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    session_date: date = Field(alias="Date")
    open: Decimal = Field(alias="Open")
    high: Decimal = Field(alias="High")
    low: Decimal = Field(alias="Low")
    close: Decimal = Field(alias="Close")
    adjusted_close: Decimal = Field(alias="Adj Close")
    volume: int = Field(alias="Volume", ge=0, strict=True)
    cash_distribution: Decimal = Field(alias="Dividends")
    split_factor: Decimal = Field(alias="Stock Splits")
    capital_gains: Decimal | None = Field(alias="Capital Gains")

    @field_validator("session_date", mode="before")
    @classmethod
    def require_exact_iso_date_token(cls, value: object) -> date:
        """Accept only a JSON string containing one canonical ISO calendar date."""
        if not isinstance(value, str) or len(value) != 10:
            raise ValueError("source dates must use exact ISO date string tokens")
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            raise ValueError("source dates must use exact ISO date string tokens") from None
        if parsed.isoformat() != value:
            raise ValueError("source dates must use exact ISO date string tokens")
        return parsed

    @field_validator(
        "open",
        "high",
        "low",
        "close",
        "adjusted_close",
        "cash_distribution",
        "split_factor",
        "capital_gains",
        mode="before",
    )
    @classmethod
    def require_json_number(cls, value: object) -> object:
        """Reject coercive numeric strings while accepting JSON integers and decimals."""
        if value is None:
            return value
        if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
            raise ValueError("source numeric fields must use JSON number tokens")
        return value

    def as_source_record(self) -> SourceRecord:
        return SourceRecord(
            session_date=self.session_date,
            open=self.open,
            high=self.high,
            low=self.low,
            close=self.close,
            adjusted_close=self.adjusted_close,
            volume=self.volume,
            cash_distribution=self.cash_distribution,
            split_factor=self.split_factor,
            capital_gains=self.capital_gains,
        )


class _YFinancePayload(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    schema_version: Literal["mrie.yfinance_payload.v1"]
    symbol: str
    history_basis: Literal["LATEST_REVISED_HISTORY"]
    interval: Literal["1d"]
    auto_adjust: Literal[False]
    actions: Literal[True]
    rows: tuple[_YFinanceRow, ...]

    @field_validator("auto_adjust", "actions", mode="before")
    @classmethod
    def require_exact_json_boolean(cls, value: object) -> object:
        """Reject numeric and string coercions at the source-schema boundary."""
        if type(value) is not bool:
            raise ValueError("source flags must use exact JSON boolean tokens")
        return value


def _reject_nonstandard_number(value: str) -> None:
    del value
    raise ValueError("nonstandard JSON number is prohibited")


def _reject_duplicate_object_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    parsed: dict[str, object] = {}
    for key, value in pairs:
        if key in parsed:
            raise ValueError("duplicate JSON object key is prohibited")
        parsed[key] = value
    return parsed


def parse_yfinance_payload(payload: bytes) -> ParsedHistory:
    """Parse the lossless source-aligned JSON shape without leaking content."""
    if type(payload) is not bytes:
        raise SourceSchemaError(
            "Source-aligned yfinance payload is malformed or drifted."
        ) from None
    result: ParsedHistory | None = None
    try:
        decoded = payload.decode("utf-8", errors="strict")
        raw = json.loads(
            decoded,
            parse_float=Decimal,
            parse_int=int,
            parse_constant=_reject_nonstandard_number,
            object_pairs_hook=_reject_duplicate_object_pairs,
        )
        parsed = _YFinancePayload.model_validate(raw)
        result = ParsedHistory(
            symbol=parsed.symbol,
            history_basis=parsed.history_basis,
            records=tuple(row.as_source_record() for row in parsed.rows),
        )
    except (
        UnicodeError,
        json.JSONDecodeError,
        InvalidOperation,
        OverflowError,
        RecursionError,
        TypeError,
        ValidationError,
        ValueError,
    ):
        pass
    if result is None:
        raise SourceSchemaError(
            "Source-aligned yfinance payload is malformed or drifted."
        ) from None
    return result


def installed_yfinance_version(root: Path | None = None) -> str:
    """Return the installed client version without importing or invoking the client."""
    locked_version = "1.7.0"
    locked_metadata_name = f"yfinance-{locked_version}.dist-info"
    if root is not None:
        site_packages = governed_lexical_path(root / ".venv/Lib/site-packages", root)
        try:
            with hold_governed_directory_inventory(site_packages, root) as entries:
                candidates = [
                    entry
                    for entry in entries
                    if entry.name.casefold().startswith("yfinance-")
                    and entry.name.casefold().endswith(".dist-info")
                ]
                if len(candidates) != 1 or candidates[0].name != locked_metadata_name:
                    raise SourceConfigurationError(
                        "The exact locked yfinance metadata is missing or ambiguous."
                    )
                candidate = candidates[0]
                if is_reparse_stat(candidate.stat_result) or not stat.S_ISDIR(
                    candidate.stat_result.st_mode
                ):
                    raise SourceConfigurationError(
                        "The installed yfinance metadata path is unsafe."
                    )
                metadata = safe_read_text(candidate.path / "METADATA", root)
                headers = Parser().parsestr(metadata, headersonly=True)
                names = headers.get_all("Name", [])
                versions = headers.get_all("Version", [])
                if headers.defects or names != ["yfinance"] or len(versions) != 1:
                    raise SourceConfigurationError("The installed yfinance metadata is malformed.")
                if versions != [locked_version]:
                    raise SourceConfigurationError(
                        "The installed yfinance client does not match the exact locked version."
                    )
                return locked_version
        except SourceConfigurationError:
            raise
        except (GovernedFileError, OSError, UnicodeError, ValueError, AttributeError, TypeError):
            raise SourceConfigurationError(
                "The installed yfinance metadata could not be read safely."
            ) from None

    version_failure: Literal["missing", "invalid"] | None = None
    try:
        installed = version("yfinance")
    except PackageNotFoundError:
        version_failure = "missing"
        installed = ""
    except Exception:
        version_failure = "invalid"
        installed = ""
    if version_failure == "missing":
        raise SourceConfigurationError("The locked yfinance client is not installed.") from None
    if version_failure == "invalid":
        raise SourceConfigurationError(
            "The installed yfinance metadata could not be read safely."
        ) from None
    if type(installed) is not str or installed != locked_version:
        raise SourceConfigurationError(
            "The installed yfinance client does not match the exact locked version."
        )
    return installed


class YFinanceAdapter:
    """Validate synthetic yfinance pages and construct accepted source manifests."""

    def __init__(
        self,
        settings: SourceSettings,
        mapping: YFinanceMapping,
        *,
        root: Path = AUTHORIZED_ROOT,
    ) -> None:
        try:
            validated_settings = SourceSettings.model_validate(
                settings.model_dump(mode="python", warnings=False), strict=True
            )
            validated_mapping = YFinanceMapping.model_validate(
                mapping.model_dump(mode="python", warnings=False), strict=True
            )
        except (
            AttributeError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ):
            raise SourceConfigurationError(
                "The governed source settings or mapping are invalid."
            ) from None
        if validated_mapping.mapping_version != validated_settings.mapping_version:
            raise SourceConfigurationError("Source mapping and settings versions disagree.")
        self._settings = validated_settings
        self._mapping = validated_mapping
        self._root = validate_project_root(root)

    def retrieve(
        self,
        request: HistoryRequest,
        client: HistoryPageClient,
        *,
        sleep: Callable[[float], None] = lambda _seconds: None,
        jitter_fraction: Callable[[], float] = lambda: 0.0,
    ) -> AdapterResult:
        """Retrieve and validate one synthetic complete page without network access."""
        _require_synthetic_client(client)
        try:
            validated_request = HistoryRequest.model_validate(
                request.model_dump(mode="python", warnings=False), strict=True
            )
        except (
            AttributeError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ):
            raise SourceRequestError("The governed history request is invalid.") from None
        policy = RetryPolicy(
            max_attempts=self._settings.retry.max_attempts,
            base_backoff_seconds=self._settings.retry.base_backoff_seconds,
            max_backoff_seconds=self._settings.retry.max_backoff_seconds,
            jitter_seconds=self._settings.retry.jitter_seconds,
        )

        def fetch_validated_page(cursor: str | None) -> ProviderPage:
            _require_synthetic_client(client)
            page = client.fetch_page(validated_request, cursor)
            try:
                return ProviderPage.model_validate(
                    page.model_dump(mode="python", warnings=False), strict=True
                )
            except (
                AttributeError,
                PydanticSerializationError,
                TypeError,
                ValidationError,
                ValueError,
            ):
                raise SourceResponseError(
                    "Provider page failed trust-boundary validation."
                ) from None

        pages = collect_pages(
            fetch_validated_page,
            policy=policy,
            max_pages=self._settings.max_pages,
            sleep=sleep,
            jitter_fraction=jitter_fraction,
        )
        if len(pages) != 1:
            raise SourceResponseError("yfinance mapping v1 requires exactly one complete page.")
        page = pages[0]
        if page.content_type.partition(";")[0].strip().casefold() != "application/json":
            raise SourceResponseError("Provider response content type is not approved.")
        if len(page.payload) > self._settings.max_response_bytes:
            raise SourceResponseError("Provider response exceeded the configured size bound.")
        identity = safe_request_identity(
            page.request_identity,
            expected_symbol=validated_request.symbol,
            allowed_hosts=self._settings.allowed_hosts,
            allowed_path_prefixes=self._settings.allowed_path_prefixes,
        )
        safe_request_identity(
            page.final_url,
            expected_symbol=validated_request.symbol,
            allowed_hosts=self._settings.allowed_hosts,
            allowed_path_prefixes=self._settings.allowed_path_prefixes,
        )
        parsed = parse_yfinance_payload(page.payload)
        if parsed.symbol != validated_request.symbol:
            raise SourceResponseError("Provider response symbol did not match the request.")
        if any(
            record.session_date < validated_request.start
            or record.session_date >= validated_request.end
            for record in parsed.records
        ):
            raise SourceResponseError("Provider response exceeded the requested date range.")
        digest = hashlib.sha256(page.payload).hexdigest().upper()
        return AdapterResult(
            request=validated_request,
            page=page,
            parsed=parsed,
            safe_request_identity=identity,
            content_sha256=digest,
        )

    def _validate_public_result(self, result: AdapterResult) -> AdapterResult:
        """Re-establish every result invariant before manifesting or publication."""
        try:
            validated = AdapterResult.model_validate(
                result.model_dump(mode="python", warnings=False), strict=True
            )
        except (
            AttributeError,
            PydanticSerializationError,
            TypeError,
            ValidationError,
            ValueError,
        ):
            raise SourceResponseError(
                "Adapter result failed complete-publication validation."
            ) from None
        page = validated.page
        if page.content_type.partition(";")[0].strip().casefold() != "application/json":
            raise SourceResponseError("Provider response content type is not approved.")
        if len(page.payload) > self._settings.max_response_bytes:
            raise SourceResponseError("Provider response exceeded the configured size bound.")
        identity = safe_request_identity(
            page.request_identity,
            expected_symbol=validated.request.symbol,
            allowed_hosts=self._settings.allowed_hosts,
            allowed_path_prefixes=self._settings.allowed_path_prefixes,
        )
        safe_request_identity(
            page.final_url,
            expected_symbol=validated.request.symbol,
            allowed_hosts=self._settings.allowed_hosts,
            allowed_path_prefixes=self._settings.allowed_path_prefixes,
        )
        if identity != validated.safe_request_identity:
            raise SourceResponseError("Adapter result request identity is not canonical.")
        if parse_yfinance_payload(page.payload) != validated.parsed:
            raise SourceResponseError("Adapter result does not match its exact provider payload.")
        return validated

    def _build_synthetic_manifest(
        self,
        result: AdapterResult,
        *,
        run_id: str,
    ) -> SourceManifest:
        first = result.parsed.records[0].session_date
        last = result.parsed.records[-1].session_date
        digest = result.content_sha256
        return SourceManifest(
            source_manifest_id=f"source-{run_id}-{digest[:16]}",
            source_name="Yahoo Finance via yfinance",
            source_version=installed_yfinance_version(self._root),
            source_type="SYNTHETIC_TEST",
            request_or_document_identity=result.safe_request_identity,
            retrieval_started_at=result.page.retrieval_started_at,
            retrieval_time=result.page.retrieval_time,
            coverage_start=datetime.combine(first, time.min, tzinfo=UTC),
            coverage_end=datetime.combine(last, time.min, tzinfo=UTC),
            publication_time=None,
            content_sha256=digest,
            byte_count=len(result.page.payload),
            record_count=len(result.parsed.records),
            source_schema_version="mrie.yfinance_payload.v1",
            schema_mapping_version=self._mapping.mapping_version,
            licensing_status="SYNTHETIC_ONLY",
            licensing_notes="Synthetic fixture only; no provider access or downloaded data.",
            retention_constraints=(),
            run_id=run_id,
            status=SourceManifestStatus.COMPLETE,
            created_at=result.page.retrieval_time,
        )

    def build_synthetic_manifest(self, result: AdapterResult, *, run_id: str) -> SourceManifest:
        """Build a complete synthetic-only source manifest bound to exact bytes."""
        validated = self._validate_public_result(result)
        return self._build_synthetic_manifest(validated, run_id=run_id)

    def publish_synthetic(
        self,
        result: AdapterResult,
        store: ImmutablePayloadStore,
        *,
        run_id: str,
    ) -> tuple[StoredPayload, SourceManifest]:
        """Persist complete synthetic bytes and return their bound manifest."""
        validated = self._validate_public_result(result)
        manifest = self._build_synthetic_manifest(validated, run_id=run_id)
        stored = store.write(validated.page.payload)
        if (
            stored.content_sha256 != manifest.content_sha256
            or stored.byte_count != manifest.byte_count
        ):
            raise SourceResponseError("Stored payload does not match its source manifest.")
        return stored, manifest
