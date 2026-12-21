"""Coordinates connectivity detection and status reporting."""

import threading

from CONNECTIVITY.connectivity_status import ConnectivityStatus
from CONNECTIVITY.internet_detector import InternetDetector
from CONNECTIVITY.connection_monitor import ConnectionMonitor


class ConnectivityManager:
    def __init__(self, detector=None, monitor_interval=15):
        self.detector = detector or InternetDetector()
        self.status = ConnectivityStatus()
        self._lock = threading.RLock()

        self.monitor = ConnectionMonitor(
            detector=self.detector,
            interval=monitor_interval,
            on_change=self._on_connection_change,
        )

    def _on_connection_change(self, available):
        with self._lock:
            self.status.internet_available = bool(available)
            self.status.update_checked_time()

    def check_connection(self):
        with self._lock:
            self.status.is_checking = True

        try:
            available = bool(self.detector.check())

            with self._lock:
                self.status.internet_available = available
                self.status.last_error = self.detector.last_error
                self.status.update_checked_time()

            return available
        finally:
            with self._lock:
                self.status.is_checking = False

    def update_ai_availability(
        self,
        online_configured=False,
        online_available=False,
        offline_available=False,
    ):
        with self._lock:
            self.status.online_provider_configured = bool(
                online_configured
            )
            self.status.online_provider_available = bool(
                online_available
            )
            self.status.offline_model_available = bool(
                offline_available
            )

    def set_mode_information(self, operating_mode, routing_policy=None):
        mode = str(operating_mode).upper()
        policy = str(routing_policy or operating_mode).upper()

        if mode not in {"ONLINE", "OFFLINE"}:
            raise ValueError("Mode must be ONLINE or OFFLINE.")

        if policy not in {"ONLINE", "OFFLINE"}:
            raise ValueError("Invalid AI routing policy.")

        with self._lock:
            self.status.operating_mode = mode
            self.status.routing_policy = policy

    def get_status(self):
        with self._lock:
            return self.status.to_dict()

    def is_internet_available(self):
        with self._lock:
            return self.status.internet_available

    def start_monitoring(self):
        self.monitor.start()

    def stop_monitoring(self):
        self.monitor.stop()

    def shutdown(self):
        self.stop_monitoring()
