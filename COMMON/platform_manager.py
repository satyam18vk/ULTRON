"""Platform detection and adapter creation for ULTRON."""

import os
import sys

from COMMON.constants import (
    PLATFORM_WINDOWS,
    PLATFORM_ANDROID,
    PLATFORM_UNKNOWN,
)
from COMMON.exceptions import PlatformNotSupportedError


def detect_platform():
    if sys.platform == "win32":
        return PLATFORM_WINDOWS

    if (
        sys.platform == "android"
        or os.getenv("ANDROID_ARGUMENT")
        or os.getenv("ANDROID_ROOT")
    ):
        return PLATFORM_ANDROID

    return PLATFORM_UNKNOWN


def create_platform_adapter(data_directory=None, url_opener=None):
    platform = detect_platform()

    if platform == PLATFORM_WINDOWS:
        from PLATFORM.WINDOWS.windows_adapter import WindowsAdapter
        return WindowsAdapter()

    if platform == PLATFORM_ANDROID:
        if data_directory is None:
            raise PlatformNotSupportedError(
                "Android requires an application-private data directory."
            )
        from PLATFORM.ANDROID.android_adapter import AndroidAdapter
        return AndroidAdapter(data_directory, url_opener=url_opener)

    raise PlatformNotSupportedError(
        "Unsupported platform: {}".format(platform)
    )
