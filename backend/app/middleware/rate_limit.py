import time
from collections import defaultdict, deque
from threading import Lock

from app.core.exceptions import RateLimitExceededError


class InMemoryRateLimiter:
    """Rate limiter ligero por ventana móvil de 60 segundos para /ai/chat."""

    def __init__(self, window_seconds: int = 60) -> None:
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, limit: int) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            queue = self._hits[key]
            while queue and queue[0] < cutoff:
                queue.popleft()
            if len(queue) >= limit:
                raise RateLimitExceededError()
            queue.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


ai_rate_limiter = InMemoryRateLimiter(window_seconds=60)
