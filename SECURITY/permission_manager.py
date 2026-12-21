"""Role-based permission checks with deny-by-default behavior."""
class PermissionManager:
    DEFAULTS = {"normal": {"chat", "read_public_knowledge"},
                "owner": {"chat", "read_public_knowledge", "manage_memory", "manage_settings"},
                "secret": {"chat", "read_public_knowledge", "manage_memory",
                           "manage_secret_memory", "manage_settings"}}
    def allowed(self, mode, permission):
        return permission in self.DEFAULTS.get(str(mode).lower(), set())
    def require(self, mode, permission):
        if not self.allowed(mode, permission): raise PermissionError("Permission denied.")
        return True
