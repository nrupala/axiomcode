import hashlib
import json
import time
from collections.abc import Callable
from functools import wraps
from typing import Any


class Cache:
    def __init__(self, max_size: int = 1000, ttl: int = 300):
        """Create an empty in-memory cache with a size cap and a per-entry TTL in seconds."""
        self.cache: dict[str, tuple[Any, float]] = {}
        self.max_size = max_size
        self.ttl = ttl

    def _key(self, *args, **kwargs) -> str:
        """Derive an MD5 cache key from the call arguments, serialised as sorted JSON."""
        key = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True)
        return hashlib.md5(key.encode()).hexdigest()

    def get(self, key: str) -> Any:
        """Return the cached value for a key, dropping and missing entries older than the TTL."""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return value
            del self.cache[key]
        return None

    def set(self, key: str, value: Any):
        """Store a value with the current timestamp, evicting the oldest entry when the cache is full."""
        if len(self.cache) >= self.max_size:
            oldest = min(self.cache.items(), key=lambda x: x[1][1])
            del self.cache[oldest[0]]
        self.cache[key] = (value, time.time())

    def memoize(self, fn: Callable) -> Callable:
        """Return a decorator that caches a function's results in this cache, keyed by its arguments."""
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = self._key(*args, **kwargs)
            result = self.get(key)
            if result is None:
                result = fn(*args, **kwargs)
                self.set(key, result)
            return result

        return wrapper


cache = Cache()


# Usage: @cache.memoize
def expensive_function(x):
    """Stand-in workload that sleeps one second and returns its input doubled."""
    time.sleep(1)  # simulate work
    return x * 2
