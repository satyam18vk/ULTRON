"""Detect internet reachability without paid API calls."""

import time
import urllib.request
import urllib.error


class InternetDetector:
    DEFAULT_ENDPOINTS = (
        "https://www.google.com/generate_204",
        "https://connectivitycheck.gstatic.com/generate_204",
    )

    def __init__(self, timeout=3, endpoints=None):
        self.timeout = max(1.0, float(timeout))
        self.endpoints = tuple(
            endpoints or self.DEFAULT_ENDPOINTS
        )
        self.last_latency = None
        self.last_error = None

    def check_endpoint(self, endpoint):
        request = urllib.request.Request(
            endpoint,
            headers={"User-Agent": "ULTRON-Connectivity-Check"},
        )
        started = time.monotonic()

        try:
            with urllib.request.urlopen(
                request, timeout=self.timeout
            ) as response:
                self.last_latency = time.monotonic() - started
                self.last_error = None
                return 200 <= response.getcode() < 400

        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self.last_latency = time.monotonic() - started
            self.last_error = str(exc)
            return False

    def check(self):
        errors = []

        for endpoint in self.endpoints:
            if self.check_endpoint(endpoint):
                return True
            if self.last_error:
                errors.append(self.last_error)

        self.last_error = "; ".join(errors) or "No endpoints configured."
        return False

    def is_connected(self):
        return self.check()

    def get_status(self):
        available = self.check()
        return {
            "internet_available": available,
            "latency_seconds": self.last_latency,
            "last_error": self.last_error,
        }
