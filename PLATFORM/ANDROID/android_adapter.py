"""Android platform adapter interface for ULTRON."""

from pathlib import Path
from urllib.parse import urlparse

from COMMON.platform_interface import PlatformInterface


class AndroidAdapter(PlatformInterface):

    def __init__(self, data_directory, url_opener=None):
        if data_directory is None:
            raise ValueError(
                "Android requires an application-private data directory."
            )

        self.data_directory = Path(data_directory)
        self.url_opener = url_opener
        self.data_directory.mkdir(parents=True, exist_ok=True)

    def get_platform_name(self):
        return "android"

    def get_app_data_dir(self):
        self.data_directory.mkdir(parents=True, exist_ok=True)
        return self.data_directory

    def open_url(self, url):
        if not isinstance(url, str):
            return False

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return False

        if not callable(self.url_opener):
            return False

        try:
            result = self.url_opener(url)
            return result is not False
        except Exception:
            return False
