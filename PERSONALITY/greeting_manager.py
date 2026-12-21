"""Greeting selection for ULTRON."""

from datetime import datetime


GREETINGS = {
    "en": {
        "morning": "Good morning! How can I help you?",
        "afternoon": "Good afternoon! How can I help you?",
        "evening": "Good evening! How can I help you?",
        "default": "Hello! I am ULTRON. How can I help you?",
    },
    "hi": {
        "morning": "सुप्रभात! मैं आपकी क्या सहायता कर सकता हूँ?",
        "afternoon": "नमस्कार! मैं आपकी क्या सहायता कर सकता हूँ?",
        "evening": "शुभ संध्या! मैं आपकी क्या सहायता कर सकता हूँ?",
        "default": "नमस्ते! मैं ULTRON हूँ। मैं आपकी क्या सहायता कर सकता हूँ?",
    },
}


def get_greeting(language="en", moment=None):
    language = "hi" if str(language).lower().startswith("hi") else "en"

    if moment is None:
        hour = datetime.now().hour
    elif isinstance(moment, int):
        hour = moment
    else:
        hour = moment.hour

    if not 0 <= hour <= 23:
        raise ValueError("Hour must be between 0 and 23.")

    if 5 <= hour < 12:
        period = "morning"
    elif 12 <= hour < 17:
        period = "afternoon"
    elif 17 <= hour < 22:
        period = "evening"
    else:
        period = "default"

    return GREETINGS[language][period]
