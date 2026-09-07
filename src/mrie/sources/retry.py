"""Bounded deterministic retries and pagination for source clients."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from functools import partial
from typing import Final, cast

from mrie.errors import (
    SourcePaginationError,
    SourcePartialResponseError,
    SourceRequestError,
    SourceRetryExhaustedError,
)
from mrie.sources.models import ProviderPage


class ProviderFailureKind(StrEnum):
    """Provider failure categories with explicit retry behavior."""

    THROTTLED = "THROTTLED"
    TIMEOUT = "TIMEOUT"
    UNAUTHORIZED = "UNAUTHORIZED"
    MALFORMED = "MALFORMED"


DEFAULT_RETRYABLE_FAILURE_KINDS: Final[frozenset[ProviderFailureKind]] = frozenset(
    {ProviderFailureKind.THROTTLED, ProviderFailureKind.TIMEOUT}
)


def _is_finite_number(value: object) -> bool:
    """Return whether a runtime value is a finite, non-boolean real number."""
    if type(value) not in {int, float}:
        return False
    try:
        return math.isfinite(cast(int | float, value))
    except OverflowError:
        return False


class ProviderRequestFailure(SourceRequestError):
    """A secret-free failure emitted by a typed provider client."""

    def __init__(
        self,
        kind: ProviderFailureKind,
        *,
        retry_after_seconds: float | None = None,
    ) -> None:
        if not isinstance(kind, ProviderFailureKind):
            raise ValueError("provider failure kind must be a ProviderFailureKind")
        if retry_after_seconds is not None and (
            not _is_finite_number(retry_after_seconds) or retry_after_seconds < 0.0
        ):
            raise ValueError("provider retry delay must be a finite, nonnegative number")
        super().__init__(f"Provider request failed with category {kind.value}.")
        self.kind = kind
        self.retry_after_seconds = retry_after_seconds


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Validated bounded retry timing."""

    max_attempts: int
    base_backoff_seconds: float
    max_backoff_seconds: float
    jitter_seconds: float

    def __post_init__(self) -> None:
        if type(self.max_attempts) is not int:
            raise ValueError("max attempts must be an integer between one and five")
        if not 1 <= self.max_attempts <= 5:
            raise ValueError("max attempts must be between one and five")
        timings = (
            self.base_backoff_seconds,
            self.max_backoff_seconds,
            self.jitter_seconds,
        )
        if not all(_is_finite_number(value) for value in timings):
            raise ValueError("retry timing must use finite, non-boolean numbers")
        if min(timings) < 0:
            raise ValueError("retry timing cannot be negative")
        if self.max_backoff_seconds < self.base_backoff_seconds:
            raise ValueError("maximum backoff cannot be below base backoff")


def execute_with_retry[T](
    operation: Callable[[], T],
    *,
    policy: RetryPolicy,
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
    retryable_failure_kinds: frozenset[ProviderFailureKind] = (DEFAULT_RETRYABLE_FAILURE_KINDS),
) -> T:
    """Execute a request with an explicitly bounded set of retryable failures."""
    if (
        type(retryable_failure_kinds) is not frozenset
        or not retryable_failure_kinds
        or any(not isinstance(kind, ProviderFailureKind) for kind in retryable_failure_kinds)
    ):
        raise ValueError("retryable provider failure kinds are invalid")
    for attempt in range(policy.max_attempts):
        terminal_error: SourceRequestError | None = None
        requested: float | None = None
        try:
            return operation()
        except ProviderRequestFailure as exc:
            if type(exc) is not ProviderRequestFailure:
                terminal_error = SourceRequestError("Provider retry metadata is invalid.")
                kind = None
                metadata_complete = False
            else:
                try:
                    metadata = object.__getattribute__(exc, "__dict__")
                    if type(metadata) is not dict:
                        raise TypeError
                    kind = metadata.get("kind")
                    requested = metadata.get("retry_after_seconds")
                    metadata_complete = "kind" in metadata and "retry_after_seconds" in metadata
                except Exception:
                    terminal_error = SourceRequestError("Provider retry metadata is invalid.")
                    kind = None
                    metadata_complete = False
            if (
                not metadata_complete
                or not isinstance(kind, ProviderFailureKind)
                or (requested is not None and (not _is_finite_number(requested) or requested < 0.0))
            ):
                terminal_error = SourceRequestError("Provider retry metadata is invalid.")
            elif kind not in retryable_failure_kinds:
                terminal_error = ProviderRequestFailure(
                    kind,
                    retry_after_seconds=requested,
                )
            elif attempt + 1 >= policy.max_attempts:
                terminal_error = SourceRetryExhaustedError(
                    "Provider request exhausted its bounded retry policy."
                )
            elif requested is not None and requested > policy.max_backoff_seconds:
                terminal_error = SourceRetryExhaustedError(
                    "Provider retry delay exceeds the bounded retry policy."
                )
        if terminal_error is not None:
            raise terminal_error from None
        jitter_value = jitter_fraction()
        if not _is_finite_number(jitter_value):
            raise ValueError("retry jitter fraction must be a finite, non-boolean number") from None
        jitter = min(max(jitter_value, 0.0), 1.0) * policy.jitter_seconds
        exponential = policy.base_backoff_seconds * (2**attempt)
        local_delay = min(policy.max_backoff_seconds, exponential + jitter)
        delay = max(local_delay, requested or 0.0)
        sleep(delay)
    raise SourceRetryExhaustedError("Provider request exhausted its bounded retry policy.")


def collect_pages(
    fetch_page: Callable[[str | None], ProviderPage],
    *,
    policy: RetryPolicy,
    max_pages: int,
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
) -> tuple[ProviderPage, ...]:
    """Collect pages in cursor order and reject partial or repeated results."""
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("maximum pages must be positive")
    pages: list[ProviderPage] = []
    cursor: str | None = None
    seen: set[str] = set()
    while True:
        page = execute_with_retry(
            partial(fetch_page, cursor),
            policy=policy,
            sleep=sleep,
            jitter_fraction=jitter_fraction,
        )
        if page.cursor != cursor:
            raise SourcePaginationError("Provider page cursor did not match the request cursor.")
        if not page.complete:
            raise SourcePartialResponseError("Partial provider response cannot be published.")
        pages.append(page)
        next_cursor = page.next_cursor
        if next_cursor is None:
            return tuple(pages)
        if len(pages) >= max_pages or next_cursor in seen or next_cursor == cursor:
            raise SourcePaginationError("Provider pagination was repeated or exceeded its bound.")
        seen.add(next_cursor)
        cursor = next_cursor
