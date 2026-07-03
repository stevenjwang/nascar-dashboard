import json
import requests
import copy
from functools import lru_cache
from config import HEADERS

def fetch_json(url: str, timeout: int = 10) -> dict | list:
    """Fetches JSON data from a URL with basic error handling. Used for LIVE feeds."""
    try:
        response = requests.get(url, timeout=timeout, headers=HEADERS)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        return {"error": str(exc)}
    except json.JSONDecodeError as exc:
        return {"error": f"Invalid JSON response: {exc}"}

@lru_cache(maxsize=128)
def _fetch_json_cached_internal(url: str, timeout: int = 10):
    """Internal memoized fetcher."""
    return fetch_json(url, timeout)

def fetch_json_cached(url: str, timeout: int = 10) -> dict | list:
    """
    Returns a deep copy of the cached JSON. 
    Deep copying prevents accidental mutation of the cached dictionaries 
    across different user sessions in the Shiny app.
    """
    return copy.deepcopy(_fetch_json_cached_internal(url, timeout))

def normalize_url(base_url: str, path: str) -> str:
    """Safely joins a base URL and a path."""
    return f"{base_url.rstrip('/')}/{path.lstrip('/')}"