"""Facade for ULTRON security services."""

import getpass

from SECURITY.authentication import Authentication
from SECURITY.memory_access import MemoryAccess
from SECURITY.mode_manager import ModeManager
from SECURITY.permission_manager import PermissionManager
from SECURITY.pin_manager import PINManager
from SECURITY.privacy_manager import PrivacyManager
from SECURITY.security_settings import SecuritySettings
from SECURITY.session_manager import SessionManager
from SECURITY.audit_logger import AuditLogger


class SecurityManager:
    def __init__(self, settings=None, pin_manager=None, secret_pin_manager=None):
        self.settings = settings or SecuritySettings.from_environment()
        owner_verifier = self.settings.get("owner_pin_verifier")
        if pin_manager is None and owner_verifier:
            pin_manager = PINManager.from_verifier(owner_verifier)
        self.pin_manager = pin_manager or PINManager()
        verifier = self.settings.get("secret_mode_verifier")
        if secret_pin_manager is None and verifier:
            secret_pin_manager = PINManager.from_verifier(verifier)
        if secret_pin_manager is self.pin_manager:
            raise ValueError("Secret Mode requires a separate verifier.")
        self.secret_pin_manager = secret_pin_manager
        self.authentication = Authentication(
            self.pin_manager,
            self.secret_pin_manager,
            max_failed_attempts=self.settings.get("lock_after_failed_attempts", 5),
        )
        secret_configured = bool(
            self.settings.get("secret_mode_enabled", False)
            and self.secret_pin_manager
            and self.secret_pin_manager.is_configured
            and self.secret_pin_manager is not self.pin_manager
        )
        self._modes = ModeManager(self.authentication, secret_configured)
        self.permissions = PermissionManager()
        self.privacy = PrivacyManager()
        self.memory_access = MemoryAccess(self.permissions, self._modes)
        self.sessions = SessionManager(
            self.settings.get("session_timeout_seconds", 900)
        )
        self.audit = AuditLogger()

    @property
    def mode(self):
        return self._modes.mode

    def enter_normal(self):
        return self._modes.enter_normal()

    def enter_owner(self, wake_phrase_detected=False, pin=None):
        return self._modes.enter_owner(wake_phrase_detected, pin)

    def enter_secret(self, secret_wake_phrase_detected=False):
        """Prompt silently for Secret verification after its distinct wake signal."""
        if not secret_wake_phrase_detected:
            return self._modes.enter_secret(False, None)
        if not self._modes.secret_enabled:
            return self._modes.enter_secret(True, None)
        self._modes.enter_normal()
        verification_pin = getpass.getpass("")
        try:
            self._modes.enter_secret(True, verification_pin)
            return True
        finally:
            verification_pin = None

    def enter_secret_silently(self, secret_wake_phrase_detected=False):
        """Explicitly named alias for the silent Secret verification path."""
        return self.enter_secret(secret_wake_phrase_detected)

    def authorize(self, permission):
        return self.permissions.require(self.mode, permission)
