"""Bounded retry handling with exponential backoff."""

import random
import time


class RetryManager:
    def __init__(
        self,
        max_attempts=3,
        base_delay=1.0,
        max_delay=10.0,
        jitter=0.2,
    ):
        self.max_attempts = max(1, int(max_attempts))
        self.base_delay = max(0.1, float(base_delay))
        self.max_delay = max(self.base_delay, float(max_delay))
        self.jitter = max(0.0, min(float(jitter), 1.0))

    def delay_for_attempt(self, attempt):
        attempt = max(1, int(attempt))

        delay = min(
            self.max_delay,
            self.base_delay * (2 ** (attempt - 1)),
        )

        return delay * random.uniform(
            1 - self.jitter,
            1 + self.jitter,
        )

    def run(self, operation):
        last_error = None

        for attempt in range(1, self.max_attempts + 1):
            try:
                return operation()
            except Exception as exc:
                last_error = exc

                if attempt < self.max_attempts:
                    time.sleep(self.delay_for_attempt(attempt))

        raise RuntimeError(
            "Operation failed after configured retry attempts."
        ) from last_error
