"""Mode-bound authorization for persistent and temporary memory."""


class MemoryAccess:
    """Derive memory access from the authenticated mode manager.

    Callers cannot elevate access by passing a mode string. A standalone memory
    store has Normal/Guest access until it is bound to a SecurityManager.
    """

    VALID_SCOPES = {"guest", "owner", "secret"}
    VISIBLE_SCOPES = {
        "normal": {"guest"},
        "owner": {"owner"},
        "secret": {"owner", "secret"},
    }

    def __init__(self, permission_manager=None, mode_manager=None):
        self.permissions = permission_manager
        self.mode_manager = mode_manager

    @property
    def mode(self):
        return getattr(self.mode_manager, "mode", "normal")

    @staticmethod
    def scope_for(record):
        if str(record.get("sensitivity", "")).lower() == "secret":
            return "secret"
        scope = record.get("access_mode")
        if scope in MemoryAccess.VALID_SCOPES:
            return scope
        return "owner" if record.get("owner_only", True) else "guest"

    def can_access(self, record):
        if not isinstance(record, dict):
            return False
        scope = self.scope_for(record)
        if scope not in self.VISIBLE_SCOPES.get(self.mode, set()):
            return False
        if scope == "secret":
            return bool(
                self.permissions
                and self.permissions.allowed(self.mode, "manage_secret_memory")
            )
        return True

    def can_read(self, record):
        return self.can_access(record)

    def can_write(self, record):
        if not self.can_access(record):
            return False
        mode = self.mode
        if mode == "normal":
            return False
        if self.permissions and not self.permissions.allowed(mode, "manage_memory"):
            return False
        return True

    def can_create_temporary(self, record):
        expected_scope = {
            "normal": "guest",
            "owner": "owner",
            "secret": "secret",
        }.get(self.mode)
        return (
            isinstance(record, dict)
            and self.scope_for(record) == expected_scope
        )

    def require_read(self, record):
        if not self.can_read(record):
            raise PermissionError("Memory access denied.")

    def require_write(self, record):
        if not self.can_write(record):
            raise PermissionError("Memory access denied.")
