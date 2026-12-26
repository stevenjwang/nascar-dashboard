import copy
import json
import threading
import time
from collections import OrderedDict

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config import HEADERS

CONNECT_TIMEOUT_SECONDS = 3.05
READ_TIMEOUT_SECONDS = 10
CACHE_MAX_ENTRIES = 128
CACHE_TTLS = {
    "cacher/drivers.json": 24 * 60 * 60,
    "race_list_basic.json": 24 * 60 * 60,
    "lap-times.json": 60,
}
DEFAULT_CACHE_TTL_SECONDS = 60 * 60

_session_local = threading.local()
_cache_lock = threading.Lock()
_response_cache = OrderedDict()


def _get_session():
    session = getattr(_session_local, "session", None)
    if session is None:
        retry = Retry(
            total=2,
            connect=2,
            read=2,
            status=2,
            backoff_factor=0.3,
            backoff_max=1,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            respect_retry_after_header=True,
            retry_after_max=2,
        )
        adapter = HTTPAdapter(
            max_retries=retry,
            pool_connections=10,
            pool_maxsize=10,
        )
        session = requests.Session()
        session.headers.update(HEADERS)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        _session_local.session = session
    return session


def fetch_json(url: str, timeout: int = READ_TIMEOUT_SECONDS) -> dict | list:
    """Fetch a JSON object/list with bounded timeouts and transient-error retries."""
    try:
        response = _get_session().get(
            url,
            timeout=(CONNECT_TIMEOUT_SECONDS, timeout),
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, (dict, list)):
            return {"error": "Invalid JSON response: expected an object or array."}
        return data
    except (json.JSONDecodeError, requests.exceptions.JSONDecodeError) as exc:
        return {"error": f"Invalid JSON response: {exc}"}
    except requests.RequestException as exc:
        return {"error": str(exc)}


def _cache_ttl(url: str) -> int:
    return next(
        (ttl for marker, ttl in CACHE_TTLS.items() if marker in url),
        DEFAULT_CACHE_TTL_SECONDS,
    )


def fetch_json_cached(url: str, timeout: int = READ_TIMEOUT_SECONDS) -> dict | list:
    """Return a defensive copy of a successful response while its TTL is valid."""
    key = (url, timeout)
    now = time.monotonic()
    with _cache_lock:
        cached = _response_cache.get(key)
        if cached is not None:
            expires_at, data = cached
            if expires_at > now:
                _response_cache.move_to_end(key)
                return copy.deepcopy(data)
            del _response_cache[key]

    data = fetch_json(url, timeout)
    if isinstance(data, dict) and "error" in data:
        return data

    with _cache_lock:
        _response_cache[key] = (time.monotonic() + _cache_ttl(url), data)
        _response_cache.move_to_end(key)
        while len(_response_cache) > CACHE_MAX_ENTRIES:
            _response_cache.popitem(last=False)
    return copy.deepcopy(data)


def clear_response_cache():
    """Clear cached endpoint data; useful when explicitly refreshing historical data."""
    with _cache_lock:
        _response_cache.clear()


def normalize_url(base_url: str, path: str) -> str:
    """Safely joins a base URL and a path."""
    return f"{base_url.rstrip('/')}/{path.lstrip('/')}"
