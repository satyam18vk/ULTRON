"""Custom exceptions for ULTRON."""


class UltronError(Exception):
    """Base exception for ULTRON."""


class ConfigurationError(UltronError):
    """Configuration error."""


class PlatformNotSupportedError(UltronError):
    """Unsupported platform."""


class AIEngineError(UltronError):
    """AI engine error."""


class StorageError(UltronError):
    """Storage operation error."""


class SecurityError(UltronError):
    """Security-related error."""


class ValidationError(UltronError):
    """Input validation error."""
