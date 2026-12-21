"""Checks online provider configuration and network reachability."""


class CloudProviderManager:
    def __init__(self, online_client=None, detector=None):
        self.online_client = online_client
        self.detector = detector

    def is_configured(self):
        client = self.online_client

        if client is None:
            return False

        checker = getattr(client, "is_configured", None)

        if not callable(checker):
            return False

        try:
            return bool(checker())
        except Exception:
            return False

    def is_network_reachable(self):
        if self.detector is None:
            return False

        try:
            return bool(self.detector.check())
        except Exception:
            return False

    def is_available(self):
        return self.is_configured() and self.is_network_reachable()

    def get_status(self):
        return {
            "configured": self.is_configured(),
            "network_reachable": self.is_network_reachable(),
            "api_authenticated": None,
        }
