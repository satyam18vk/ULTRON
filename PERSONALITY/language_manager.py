"""Language selection utilities for ULTRON."""

from COMMON.constants import SUPPORTED_LANGUAGES
from COMMON.helpers import normalize_language


def detect_language(text):
    if not isinstance(text, str):
        return "en"

    for character in text:
        if "\u0900" <= character <= "\u097f":
            return "hi"

    return "en"


def select_language(text="", preference="auto"):
    preference = str(preference).strip().lower()

    if preference == "auto":
        return detect_language(text)

    language = normalize_language(preference)

    if language not in SUPPORTED_LANGUAGES:
        return "en"

    return language


def get_language_name(language):
    language = normalize_language(language)

    return {
        "en": "English",
        "hi": "Hindi",
    }[language]
