from dataclasses import dataclass
import json
from urllib import error, request

class HttpClientError(Exception):
    """Base error for HTTP client failures."""

@dataclass(frozen=True)
class HttpResponse:
    status: int
    body: dict

def fetch_json(url: str, timeout_seconds: float = 2.5) -> HttpResponse:
    req = request.Request(
        url=url,
        headers={"Accept": "application/json", "User-Agent": "fde-week1-client/1.0"},
        method="GET",
    )
    try:
        with request.urlopen(req, timeout=timeout_seconds) as resp:
            raw_text = resp.read().decode("utf-8")
            parsed = json.loads(raw_text) if raw_text.strip() else {}
            if not isinstance(parsed, dict):
                raise HttpClientError("Expected JSON object response")
            return HttpResponse(status=resp.status, body=parsed)
    except error.HTTPError as exc:
        raise HttpClientError(f"HTTP {exc.code} from {url}") from exc
    except error.URLError as exc:
        raise HttpClientError(f"Network/timeout error for {url}: {exc.reason}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HttpClientError(f"Invalid JSON payload from {url}") from exc

def main() -> None:
    for url in (
        "https://httpbin.org/get",
        "https://httpbin.org/status/404",
        "https://httpbin.org/status/500",
    ):
        try:
            res = fetch_json(url, timeout_seconds=3.0)
            print("OK:", url, "status=", res.status)
        except HttpClientError as exc:
            print("CAUGHT:", url, "->", exc)


if __name__ == "__main__":
    main()