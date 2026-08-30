"""Secret-safe provider endpoint validation."""

from __future__ import annotations

from collections.abc import Iterable
from urllib.parse import urlsplit, urlunsplit

from mrie.errors import SourceResponseError


def safe_request_identity(
    url: str,
    *,
    allowed_hosts: Iterable[str],
    allowed_path_prefixes: Iterable[str],
) -> str:
    """Validate an HTTPS provider URL and remove all query/fragment material."""
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError:
        raise SourceResponseError("Provider response URL is invalid.") from None
    host = parsed.hostname.casefold() if parsed.hostname else ""
    allowed = {item.casefold() for item in allowed_hosts}
    prefixes = tuple(allowed_path_prefixes)
    if (
        parsed.scheme.casefold() != "https"
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or port not in (None, 443)
        or host not in allowed
        or not any(parsed.path.startswith(prefix) for prefix in prefixes)
    ):
        raise SourceResponseError("Provider response crossed the approved endpoint boundary.")
    return urlunsplit(("https", host, parsed.path, "", ""))
