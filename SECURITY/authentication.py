"""Authentication helpers for Owner and Secret modes.

Wake phrase detection is only a first gate. Secret Mode uses a separate
credential verifier and never falls back to the Owner PIN.
"""

import time


class Authentication:
    def __init__(
        self,
        pin_manager=None,
        secret_pin_manager=None,
        max_failed_attempts=5,
        lockout_seconds=300,
    ):
        self.pin_manager = pin_manager
        self.secret_pin_manager = secret_pin_manager
        self.max_failed_attempts = max(1, int(max_failed_attempts))
        self.lockout_seconds = max(1, int(lockout_seconds))
        self._failed_attempts = 0
        self._locked_until = None

    def _clear_expired_lockout(self):
        if self._locked_until is not None and time.monotonic() >= self._locked_until:
            self._locked_until = None
            self._failed_attempts = 0

    @property
    def is_locked_out(self):
        self._clear_expired_lockout()
        return self._locked_until is not None

    @property
    def failed_attempts(self):
        self._clear_expired_lockout()
        return self._failed_attempts

    def _record_failure(self):
        self._failed_attempts += 1
        if self._failed_attempts >= self.max_failed_attempts:
            self._locked_until = time.monotonic() + self.lockout_seconds

    def _record_success(self):
        self._failed_attempts = 0
        self._locked_until = None

    def verify_pin(self, pin):
        return bool(self.pin_manager and self.pin_manager.verify(pin))

    def authenticate_owner(self, wake_phrase_detected=False, pin=None):
        if self.is_locked_out:
            return False
        ok = bool(wake_phrase_detected and self.verify_pin(pin))
        if ok:
            self._record_success()
        else:
            self._record_failure()
        return ok

    def authenticate_secret(
        self,
        secret_wake_phrase_detected=False,
        verification_pin=None,
        enabled=False,
    ):
        if self.is_locked_out:
            return False
        ok = bool(
            enabled
            and secret_wake_phrase_detected
            and self.secret_pin_manager
            and self.secret_pin_manager.is_configured
            and self.secret_pin_manager is not self.pin_manager
            and not self.verify_pin(verification_pin)
            and self.secret_pin_manager.verify(verification_pin)
        )
        if ok:
            self._record_success()
        else:
            self._record_failure()
        return ok
