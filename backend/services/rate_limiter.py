"""Safe rate limiter shim - works even if countermeasures pkg fails to import."""
import time
from collections import deque

class RateLimiter:
    def __init__(self, max_requests=10, time_window=60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()

    def _cleanup(self):
        current = time.time()
        while self.requests and self.requests[0] <= current - self.time_window:
            self.requests.popleft()

    def wait_if_needed(self):
        self._cleanup()
        if len(self.requests) >= self.max_requests:
            oldest = self.requests[0]
            wait = self.time_window - (time.time() - oldest) + 0.1
            if wait > 0:
                time.sleep(wait)
            self._cleanup()
        self.requests.append(time.time())
