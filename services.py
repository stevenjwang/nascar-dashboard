import copy
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime

from config import BASE_URL_DEFAULT
from utils import fetch_json, fetch_json_cached, normalize_url

LIVE_CACHE_TTL_SECONDS = 10
LIVE_FAILURE_CACHE_TTL_SECONDS = 5
LIVE_STALE_MAX_SECONDS = 60

_live_feed_executor = ThreadPoolExecutor(
    max_workers=3,
    thread_name_prefix="nascar-live-feed",
)
_live_cache_lock = threading.Lock()
_live_snapshot_cache = None
_live_snapshot_expires_at = 0.0
_live_last_successful_snapshot = None
_live_last_success_at = 0.0
_live_refresh_future = None


def _validate_records(data, endpoint, key=None, required=True):
    if isinstance(data, dict) and "error" in data:
        return data

    if key is None:
        records = data
    elif isinstance(data, dict):
        records = data.get(key)
    else:
        return {"error": f"Invalid {endpoint} response: expected an object."}

    if records is None and not required:
        return data
    if not isinstance(records, list) or any(
        not isinstance(row, dict) for row in records
    ):
        return {"error": f"Invalid {endpoint} response: expected a list of records."}
    return data


def fetch_dashboard_data():
    global _live_snapshot_cache, _live_snapshot_expires_at
    global _live_last_successful_snapshot, _live_last_success_at
    global _live_refresh_future

    now = time.monotonic()
    with _live_cache_lock:
        if _live_snapshot_cache is not None and _live_snapshot_expires_at > now:
            return copy.deepcopy(_live_snapshot_cache)

        if _live_refresh_future is None:
            refresh_future = Future()
            _live_refresh_future = refresh_future
            is_refresh_owner = True
        else:
            refresh_future = _live_refresh_future
            is_refresh_owner = False

    if not is_refresh_owner:
        return copy.deepcopy(refresh_future.result())

    try:
        data = _fetch_dashboard_data()
        now = time.monotonic()
        has_errors = any(
            isinstance(data.get(name), dict) and "error" in data[name]
            for name in ("feed", "flag_data", "points_data")
        )

        with _live_cache_lock:
            if has_errors:
                if (
                    _live_last_successful_snapshot is not None
                    and now - _live_last_success_at <= LIVE_STALE_MAX_SECONDS
                ):
                    data = {
                        **copy.deepcopy(_live_last_successful_snapshot),
                        "is_stale": True,
                    }
                else:
                    data["is_stale"] = False
                cache_ttl = LIVE_FAILURE_CACHE_TTL_SECONDS
            else:
                data["is_stale"] = False
                _live_last_successful_snapshot = copy.deepcopy(data)
                _live_last_success_at = now
                cache_ttl = LIVE_CACHE_TTL_SECONDS

            _live_snapshot_cache = data
            _live_snapshot_expires_at = now + cache_ttl
            _live_refresh_future = None
            refresh_future.set_result(data)

        return copy.deepcopy(data)
    except Exception as exc:
        with _live_cache_lock:
            _live_refresh_future = None
            refresh_future.set_exception(exc)
        raise


def _fetch_dashboard_data():
    urls = {
        "feed": normalize_url(BASE_URL_DEFAULT, "live/feeds/live-feed.json"),
        "flag_data": normalize_url(BASE_URL_DEFAULT, "live/feeds/live-flag-data.json"),
        "points_data": normalize_url(BASE_URL_DEFAULT, "live/feeds/live-points.json"),
    }
    requests_by_name = {
        name: _live_feed_executor.submit(fetch_json, url)
        for name, url in urls.items()
    }
    data = {
        name: future.result()
        for name, future in requests_by_name.items()
    }
    data["feed"] = _validate_records(
        data["feed"], "live feed vehicles", "vehicles", required=False
    )
    if isinstance(data["feed"], dict) and "error" not in data["feed"]:
        data["feed"].setdefault("vehicles", [])
        if data["feed"]["vehicles"] is None:
            data["feed"]["vehicles"] = []
    data["flag_data"] = _validate_records(data["flag_data"], "live flag data")
    data["points_data"] = _validate_records(data["points_data"], "live points")
    return {
        **data,
        "updated_at": datetime.now(),
    }


def fetch_loop_year_resources(year):
    if not year:
        return {}, {}

    race_data = fetch_json_cached(
        normalize_url(BASE_URL_DEFAULT, f"cacher/{year}/race_list_basic.json")
    )
    if not isinstance(race_data, dict):
        race_data = {"error": "Invalid race-list response: expected an object."}
    drivers_data = fetch_json_cached(
        normalize_url(BASE_URL_DEFAULT, "cacher/drivers.json")
    )

    if isinstance(drivers_data, dict) and "error" not in drivers_data:
        driver_list = drivers_data.get("response", [])
    elif isinstance(drivers_data, list):
        driver_list = drivers_data
    else:
        driver_list = []
    if not isinstance(driver_list, list) or any(
        not isinstance(driver, dict) for driver in driver_list
    ):
        driver_list = []
    drivers_map = {
        int(driver["Nascar_Driver_ID"]): driver.get("Full_Name", "Unknown")
        for driver in driver_list
        if driver.get("Nascar_Driver_ID") is not None
        and str(driver["Nascar_Driver_ID"]).isdigit()
    }
    return race_data, drivers_map


def fetch_loop_lap_data(year, series, race_id):
    if not race_id or race_id == "0":
        return None

    url = normalize_url(
        BASE_URL_DEFAULT,
        f"cacher/{year}/{series}/{race_id}/lap-times.json",
    )
    data = fetch_json_cached(url)
    if isinstance(data, dict) and "error" in data:
        return data
    if not isinstance(data, dict):
        return {"error": "Invalid lap-times response: expected an object."}
    if "laps" in data and (
        not isinstance(data["laps"], list)
        or any(not isinstance(entry, dict) for entry in data["laps"])
    ):
        return {"error": "Invalid lap-times response: expected a list of drivers."}
    return data


def fetch_loop_stats(year, series, race_id):
    url = normalize_url(
        BASE_URL_DEFAULT,
        f"loopstats/prod/{year}/{series}/{race_id}.json",
    )
    data = fetch_json_cached(url)
    return _validate_loop_stats(data)


def _validate_loop_stats(data):
    if isinstance(data, dict) and "error" in data:
        return data
    if isinstance(data, list):
        if not data:
            return data
        if not isinstance(data[0], dict):
            return {"error": "Invalid loop-stats response: expected an object."}
        drivers = data[0].get("drivers", [])
    elif isinstance(data, dict):
        drivers = data.get("drivers", [])
    else:
        return {"error": "Invalid loop-stats response: expected an object or array."}

    if not isinstance(drivers, list) or any(
        not isinstance(driver, dict) for driver in drivers
    ):
        return {"error": "Invalid loop-stats response: expected a list of drivers."}
    return data


def extract_loop_stats_drivers(data):
    if isinstance(data, list) and data:
        return data[0].get("drivers", [])
    return data.get("drivers", [])
