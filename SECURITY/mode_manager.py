"""Controls Normal, Owner, and opt-in Secret modes.

Mode changes are available only through the authenticated transition methods.
"""


class ModeManager:
    MODES = {"normal", "owner", "secret"}

    def __init__(self, authentication=None, secret_enabled=False):
        self.authentication = authentication
        self.secret_enabled = bool(secret_enabled)
        self._mode = "normal"

    @property
    def mode(self):
        return self._mode

    def enter_normal(self):
        self._mode = "normal"
        return self._mode

    def enter_owner(self, wake_phrase_detected=False, pin=None):
        self._mode = "normal"
        if not (
            self.authentication
            and self.authentication.authenticate_owner(wake_phrase_detected, pin)
        ):
            raise PermissionError("Owner authentication failed.")
        self._mode = "owner"
        return self._mode

    def enter_secret(
        self,
        secret_wake_phrase_detected=False,
        verification_pin=None,
    ):
        # A failed attempt always drops any previous elevated mode.
        self._mode = "normal"
        if not (
            self.authentication
            and self.authentication.authenticate_secret(
                secret_wake_phrase_detected=secret_wake_phrase_detected,
                verification_pin=verification_pin,
                enabled=self.secret_enabled,
            )
        ):
            raise PermissionError("Authentication failed.")
        self._mode = "secret"
        return self._mode
