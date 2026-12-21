"""Background connectivity monitoring with stable state changes."""

import threading


class ConnectionMonitor:
    def __init__(
        self,
        detector,
        interval=15,
        on_change=None,
        consecutive_checks=2,
    ):
        self.detector = detector
        self.interval = max(3.0, float(interval))
        self.on_change = on_change
        self.consecutive_checks = max(1, int(consecutive_checks))

        self._state = None
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread = None

    def get_state(self):
        with self._lock:
            return self._state

    def check_once(self):
        try:
            result = bool(self.detector.check())
        except Exception:
            result = False

        with self._lock:
            previous = self._state

        if previous is None or result == previous:
            with self._lock:
                self._state = result
            return result

        for _ in range(self.consecutive_checks - 1):
            if self._stop_event.wait(0.5):
                return previous

            try:
                repeated = bool(self.detector.check())
            except Exception:
                repeated = False

            if repeated != result:
                return previous

        with self._lock:
            self._state = result

        if self.on_change:
            try:
                self.on_change(result)
            except Exception:
                pass

        return result

    def _monitor_loop(self):
        while not self._stop_event.is_set():
            self.check_once()
            self._stop_event.wait(self.interval)

    def start(self):
        with self._lock:
            if self._thread and self._thread.is_alive():
                return

            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._monitor_loop,
                name="ULTRON-ConnectionMonitor",
                daemon=True,
            )
            self._thread.start()

    def stop(self):
        self._stop_event.set()

        with self._lock:
            thread = self._thread

        if thread and thread.is_alive():
            thread.join(timeout=4)

    def is_running(self):
        with self._lock:
            return bool(self._thread and self._thread.is_alive())
