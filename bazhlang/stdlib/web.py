"""Simple HTTP client. Only fetch URLs explicitly supplied by the caller."""

from urllib.request import Request, urlopen
from urllib.parse import urlparse

def fetch(url, timeout=10):
    parsed = urlparse(str(url))
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Only valid HTTP and HTTPS URLs are supported.")

    request = Request(
        str(url),
        headers={"User-Agent": "Bazh/2.0"}
    )

    with urlopen(request, timeout=min(max(float(timeout), 1), 20)) as response:
        body = response.read(2 * 1024 * 1024 + 1)
        if len(body) > 2 * 1024 * 1024:
            raise ValueError("Response exceeds 2 MiB.")
        return {
            "status": response.status,
            "headers": dict(response.headers),
            "body": body.decode("utf-8", errors="replace")
        }
