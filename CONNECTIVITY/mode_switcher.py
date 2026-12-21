"""Controls manual ONLINE and OFFLINE operating modes."""


class ModeSwitcher:
    VALID_MODES = {"ONLINE", "OFFLINE"}

    def __init__(self, initial_mode="OFFLINE", ai_router=None):
        self.ai_router = ai_router
        self.mode = "OFFLINE"
        self.set_mode(initial_mode)

    def set_mode(self, mode):
        normalized = str(mode).strip().upper()

        if normalized not in self.VALID_MODES:
            raise ValueError(
                "Operating mode must be ONLINE or OFFLINE."
            )

        if self.ai_router is not None:
            self.ai_router.set_mode(normalized)

        self.mode = normalized
        return self.mode

    def get_mode(self):
        return self.mode
