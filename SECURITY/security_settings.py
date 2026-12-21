"""Security configuration defaults and secret-free environment loading."""

import json
import os


DEFAULT_SECURITY_SETTINGS = {
    "secret_mode_enabled": False,
    "secret_mode_verifier": None,
    "owner_pin_configured": False,
    "owner_pin_verifier": None,
    "lock_after_failed_attempts": 5,
    "session_timeout_seconds": 900,
}


class SecuritySettings:
    def __init__(self, values=None):
        self.values = dict(DEFAULT_SECURITY_SETTINGS)
        self.values.update(values or {})
        self.values["secret_mode_enabled"] = bool(
            self.values.get("secret_mode_enabled", False)
        )

    @classmethod
    def from_environment(cls):
        enabled = os.getenv("ULTRON_SECRET_MODE_ENABLED", "false").lower() == "true"
        raw_verifier = os.getenv("ULTRON_SECRET_MODE_PIN_VERIFIER", "").strip()
        verifier = None
        if raw_verifier:
            try:
                candidate = json.loads(raw_verifier)
                if not isinstance(candidate, dict):
                    raise ValueError
                # Validate the hash representation without logging its contents.
                from SECURITY.pin_manager import PINManager
                verifier = PINManager.from_verifier(candidate).export_verifier()
                if verifier is None:
                    raise ValueError
            except (KeyError, TypeError, ValueError, OverflowError):
                raise ValueError(
                    "Secret Mode verifier configuration is invalid."
                ) from None
        raw_owner_verifier = os.getenv("ULTRON_OWNER_PIN_VERIFIER", "").strip()
        owner_verifier = None
        if raw_owner_verifier:
            try:
                candidate = json.loads(raw_owner_verifier)
                if not isinstance(candidate, dict):
                    raise ValueError
                from SECURITY.pin_manager import PINManager
                owner_verifier = PINManager.from_verifier(candidate).export_verifier()
                if owner_verifier is None:
                    raise ValueError
            except (KeyError, TypeError, ValueError, OverflowError):
                raise ValueError(
                    "Owner PIN verifier configuration is invalid."
                ) from None
        return cls({
            "secret_mode_enabled": enabled,
            "secret_mode_verifier": verifier,
            "owner_pin_configured": owner_verifier is not None,
            "owner_pin_verifier": owner_verifier,
        })

    def get(self, key, default=None):
        return self.values.get(key, default)

    def update(self, key, value):
        if key not in DEFAULT_SECURITY_SETTINGS:
            raise KeyError(key)
        if key == "secret_mode_enabled":
            value = bool(value)
        self.values[key] = value
