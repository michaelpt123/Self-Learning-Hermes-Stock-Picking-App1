"""Bounded deterministic retries and pagination for source clients."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from functools import partial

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


class ProviderRequestFailure(SourceRequestError):
    """A secret-free failure emitted by a typed provider client."""

    def __init__(
        self,
        kind: ProviderFailureKind,
        *,
        retry_after_seconds: float | None = None,
    ) -> None:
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
        if not 1 <= self.max_attempts <= 5:
            raise ValueError("max attempts must be between one and five")
        if min(self.base_backoff_seconds, self.max_backoff_seconds, self.jitter_seconds) < 0:
            raise ValueError("retry timing cannot be negative")
        if self.max_backoff_seconds < self.base_backoff_seconds:
            raise ValueError("maximum backoff cannot be below base backoff")


def execute_with_retry[T](
    operation: Callable[[], T],
    *,
    policy: RetryPolicy,
    sleep: Callable[[float], None],
    jitter_fraction: Callable[[], float],
) -> T:
    """Execute a request with bounded retry only for throttling and timeouts."""
    for attempt in range(policy.max_attempts):
        try:
            return operation()
        except ProviderRequestFailure as exc:
            retryable = exc.kind in {ProviderFailureKind.THROTTLED, ProviderFailureKind.TIMEOUT}
            if not retryable:
                raise
            if attempt + 1 >= policy.max_attempts:
                raise SourceRetryExhaustedError(
                    "Provider request exhausted its bounded retry policy."
                ) from None
            jitter = min(max(jitter_fraction(), 0.0), 1.0) * policy.jitter_seconds
            exponential = policy.base_backoff_seconds * (2**attempt)
            requested = exc.retry_after_seconds or 0.0
            delay = min(policy.max_backoff_seconds, max(exponential + jitter, requested))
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
    if max_pages < 1:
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
