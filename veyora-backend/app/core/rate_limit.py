"""Small in-memory limiters (single server process). Good enough for a portfolio demo;
a multi-instance deployment would move this to Redis."""
import threading
import time
from collections import defaultdict, deque

from app.core.errors import RateLimitedError


class RequestLimiter:
    """Allow at most `max_events` per `window_seconds` for each key (sliding window)."""

    def __init__(self, max_events: int, window_seconds: int):
        self.max_events = max_events
        self.window = window_seconds
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            q = self._events[key]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.max_events:
                retry = max(1, int(self.window - (now - q[0])))
                raise RateLimitedError("Too many requests. Please try again later.", headers={"Retry-After": str(retry)})
            q.append(now)
            if len(self._events) > 10_000:  # keep memory bounded
                for k in [k for k, v in self._events.items() if not v or now - v[-1] > self.window]:
                    self._events.pop(k, None)


class LoginThrottle:
    """After `max_failures` wrong logins for a key, block that key for `lock_seconds`."""

    def __init__(self, max_failures: int = 5, lock_seconds: int = 30):
        self.max_failures = max_failures
        self.lock_seconds = lock_seconds
        self._failures: dict[str, int] = {}
        self._locked_until: dict[str, float] = {}
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        with self._lock:
            until = self._locked_until.get(key, 0.0)
            now = time.monotonic()
            if now < until:
                raise RateLimitedError(
                    "Too many failed logins. Please wait a moment and try again.",
                    headers={"Retry-After": str(int(until - now) + 1)},
                )

    def register_failure(self, key: str) -> None:
        with self._lock:
            self._failures[key] = self._failures.get(key, 0) + 1
            if self._failures[key] >= self.max_failures:
                self._locked_until[key] = time.monotonic() + self.lock_seconds
                self._failures[key] = 0

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)
