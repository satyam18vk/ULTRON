"""Privacy-first manager for explicitly approved sync tasks."""

import threading


class SyncManager:
    def __init__(self):
        self._queue = []
        self._lock = threading.RLock()

    def add_task(self, task, approved=False, guest_data=False):
        if not approved:
            raise PermissionError(
                "Synchronization requires explicit approval."
            )

        if guest_data:
            raise PermissionError(
                "Guest session data cannot be synchronized."
            )

        if not callable(task):
            raise TypeError("Task must be callable.")

        with self._lock:
            self._queue.append(task)
            return len(self._queue)

    def pending_count(self):
        with self._lock:
            return len(self._queue)

    def run_pending(self, online=False):
        if not online:
            raise RuntimeError(
                "Synchronization is permitted only while ONLINE."
            )

        with self._lock:
            tasks = list(self._queue)
            self._queue.clear()

        completed = 0
        failed = []

        for task in tasks:
            try:
                task()
                completed += 1
            except Exception as exc:
                failed.append((task, exc))

        if failed:
            with self._lock:
                self._queue = [
                    task for task, _ in failed
                ] + self._queue

        return {
            "completed": completed,
            "failed": len(failed),
            "pending": self.pending_count(),
        }

    def clear(self):
        with self._lock:
            self._queue.clear()
