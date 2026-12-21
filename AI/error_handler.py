"""Structured AI error handling for ULTRON."""

import logging
from dataclasses import dataclass
from typing import Optional


@dataclass
class AIError:
    code: str
    message: str
    retryable: bool = False
    provider: Optional[str] = None
    details: Optional[str] = None


class AIErrorHandler:
    """Converts technical failures into structured safe error information."""

    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger("ULTRON.AI")

    def classify(self, error, provider=None):
        name = type(error).__name__
        message = str(error) or name

        if isinstance(error, TimeoutError):
            code = "TIMEOUT"
            retryable = True
        elif isinstance(error, ConnectionError):
            code = "CONNECTION_ERROR"
            retryable = True
        elif isinstance(error, FileNotFoundError):
            code = "MODEL_NOT_FOUND"
            retryable = False
        elif isinstance(error, PermissionError):
            code = "PERMISSION_DENIED"
            retryable = False
        elif isinstance(error, ValueError):
            code = "INVALID_CONFIGURATION"
            retryable = False
        else:
            code = "AI_ENGINE_ERROR"
            retryable = False

        return AIError(
            code=code,
            message=message,
            retryable=retryable,
            provider=provider,
            details=name,
        )

    def handle(self, error, provider=None):
        result = self.classify(error, provider=provider)

        self.logger.error(
            "AI failure code=%s provider=%s type=%s",
            result.code,
            result.provider,
            result.details,
        )

        return result

    def user_message(self, ai_error, language="en"):
        if language == "hi":
            messages = {
                "TIMEOUT": "AI सेवा से उत्तर मिलने में समय समाप्त हो गया।",
                "CONNECTION_ERROR": "AI सेवा से कनेक्शन नहीं हो पाया।",
                "MODEL_NOT_FOUND": "स्थानीय AI मॉडल नहीं मिला।",
                "PERMISSION_DENIED": "AI मॉडल तक पहुँच की अनुमति नहीं है।",
                "INVALID_CONFIGURATION": "AI सेटिंग में समस्या है।",
                "AI_ENGINE_ERROR": "AI इंजन में समस्या आई।",
            }
        else:
            messages = {
                "TIMEOUT": "The AI request timed out.",
                "CONNECTION_ERROR": "Could not connect to the AI service.",
                "MODEL_NOT_FOUND": "The local AI model could not be found.",
                "PERMISSION_DENIED": "Permission to access the AI model was denied.",
                "INVALID_CONFIGURATION": "The AI configuration is invalid.",
                "AI_ENGINE_ERROR": "The AI engine encountered an error.",
            }

        return messages.get(
            ai_error.code,
            messages["AI_ENGINE_ERROR"],
        )
