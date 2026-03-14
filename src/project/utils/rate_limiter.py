import time


class RateLimiter:
    def __init__(self, cooldown_seconds: float = 0.0):
        self.cooldown_seconds = cooldown_seconds
        self._last_run = 0.0

    def allow(self) -> bool:
        now = time.time()
        if now - self._last_run < self.cooldown_seconds:
            return False
        self._last_run = now
        return True
