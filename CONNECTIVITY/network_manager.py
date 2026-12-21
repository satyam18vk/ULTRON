"""Basic network information and DNS reachability checks."""

import socket


class NetworkManager:
    def __init__(self, timeout=2):
        self.timeout = max(0.5, float(timeout))

    def resolve_host(self, host, port=443):
        try:
            socket.getaddrinfo(
                host, port, type=socket.SOCK_STREAM
            )
            return True
        except (socket.gaierror, OSError):
            return False

    def get_network_status(self):
        return {
            "dns_available": self.resolve_host("www.google.com"),
        }
