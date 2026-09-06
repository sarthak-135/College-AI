"""Simple in-memory cache for recommendation results."""
import hashlib
import json
import threading
import time
from typing import Optional

_cache: dict[str, tuple[float, list]] = {}
_lock = threading.Lock()
CACHE_TTL = 300  # 5 minutes


def _make_key(profile_json: str) -> str:
    return hashlib.sha256(profile_json.encode()).hexdigest()


def get_cached_result(profile_json: str) -> Optional[list]:
    key = _make_key(profile_json)
    with _lock:
        entry = _cache.get(key)
        if entry and (time.time() - entry[0]) < CACHE_TTL:
            return entry[1]
        if entry:
            del _cache[key]
    return None


def set_cached_result(profile_json: str, results: list):
    key = _make_key(profile_json)
    with _lock:
        _cache[key] = (time.time(), results)


def clear_cache():
    with _lock:
        _cache.clear()
