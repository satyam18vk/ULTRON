"""Windows platform adapter for ULTRON."""

import os
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

from COMMON.platform_interface import PlatformInterface


class WindowsAdapter(PlatformInterface):

    def get_platform_name(self):
        return "windows"

    def get_app_data_dir(self):
        base = os.getenv("LOCALAPPDATA")

        if base:
            directory = Path(base) / "ULTRON"
        else:
            directory = Path.home() / "AppData" / "Local" / "ULTRON"

        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def open_url(self, url):
        if not isinstance(url, str):
            return False

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return False

        try:
            return bool(webbrowser.open(url))
        except Exception:
            return False
