"""Secret-safe provider endpoint validation."""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import unquote, urlsplit, urlunsplit

from mrie.errors import SourceResponseError


def _has_unsafe_url_character(value: str) -> bool:
    """Reject whitespace plus Unicode control and invisible-format characters."""
    return any(
        character.isspace() or unicodedata.category(character).startswith("C")
        for character in value
    )


def safe_request_identity(
    url: str,
    *,
    expected_symbol: str,
    allowed_hosts: tuple[str, ...],
    allowed_path_prefixes: tuple[str, ...],
) -> str:
    """Validate one exact symbol-bound HTTPS URL and remove query/fragment material."""
    if (
        type(url) is not str
        or type(expected_symbol) is not str
        or type(allowed_hosts) is not tuple
        or type(allowed_path_prefixes) is not tuple
        or any(type(item) is not str for item in allowed_hosts)
        or any(type(item) is not str for item in allowed_path_prefixes)
    ):
        raise SourceResponseError("Provider response URL is invalid.") from None
    if url != url.strip() or "\\" in url or _has_unsafe_url_character(url):
        raise SourceResponseError("Provider response URL is invalid.")
    try:
        parsed = urlsplit(url)
        port = parsed.port
        decoded_path = unquote(parsed.path, encoding="utf-8", errors="strict")
        decoded_query = unquote(parsed.query, encoding="utf-8", errors="strict")
        decoded_fragment = unquote(parsed.fragment, encoding="utf-8", errors="strict")
    except (UnicodeError, ValueError):
        raise SourceResponseError("Provider response URL is invalid.") from None
    host = parsed.hostname.casefold() if parsed.hostname else ""
    allowed = {item.casefold() for item in allowed_hosts}
    prefixes = tuple(allowed_path_prefixes)
    symbol_is_safe = re.fullmatch(r"[A-Z][A-Z0-9.:-]*", expected_symbol) is not None
    path_has_control = _has_unsafe_url_character(decoded_path)
    path_segments = decoded_path.split("/")
    path_is_plain = (
        decoded_path == parsed.path
        and "%" not in parsed.path
        and "\\" not in decoded_path
        and not path_has_control
        and all(segment not in {".", ".."} for segment in path_segments)
    )
    expected_paths = {
        f"{prefix}{expected_symbol}"
        for prefix in prefixes
        if prefix.startswith("/")
        and prefix.endswith("/")
        and "%" not in prefix
        and "\\" not in prefix
        and all(segment not in {".", ".."} for segment in prefix.split("/"))
    }
    if (
        parsed.scheme.casefold() != "https"
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or port not in (None, 443)
        or host not in allowed
        or not symbol_is_safe
        or _has_unsafe_url_character(decoded_query)
        or _has_unsafe_url_character(decoded_fragment)
        or not path_is_plain
        or decoded_path not in expected_paths
    ):
        raise SourceResponseError("Provider response crossed the approved endpoint boundary.")
    return urlunsplit(("https", host, decoded_path, "", ""))
