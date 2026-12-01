"""Token Bucket Rate Limiter"""

import threading
import time


class RateLimiter:
    def __init__(self, rate=10, per=1.0):
        """Create a token-bucket limiter starting full, with a lock for thread-safe access."""
        self.rate = rate
        self.per = per
        self.tokens = float(rate)
        self.last_update = time.time()
        self.lock = threading.Lock()

    def allow(self):
        """Refill tokens by elapsed time and consume one when available, returning whether the call is allowed."""
        with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            self.tokens = min(self.rate, self.tokens + elapsed * (self.rate / self.per))
            self.last_update = now
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            return False

    def wait(self):
        """Block, polling every 10 ms, until a token becomes available."""
        while not self.allow():
            time.sleep(0.01)
